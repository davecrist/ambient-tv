"""
Ambient TV Art Show — FastAPI server
Serves the static files and provides API endpoints for managing:
  - Images in the art/ folder
  - City list for weather
  - Countdown target date

Run:  pip install fastapi uvicorn python-multipart
      python server.py
"""

import json
import os
import shutil
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List
import uvicorn

BASE_DIR = Path(__file__).resolve().parent
ART_DIR = BASE_DIR / "art"
CONFIG_FILE = BASE_DIR / "config.json"

app = FastAPI()

# ─── Config helpers ───────────────────────────────────────────────

DEFAULT_CONFIG = {
    "cities": [
        "Columbia,Maryland,United States",
        "Lake Worth,Florida,United States",
        "Montgomery,Vermont,United States",
        "Positano,Campania,Italy",
        "Tiverton,Rhode Island,United States",
        "Lyman,South Carolina,United States",
        "Key West,Florida,United States"
    ],
    "countdownDate": "2027-01-01T00:00:00",
    "visibility": {
        "countdown": True,
        "time": True,
        "weather": True,
        "overlayPosition": "left"
    }
}


def load_config() -> dict:
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return DEFAULT_CONFIG.copy()


def save_config(cfg: dict):
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)


# Initialize config file if it doesn't exist
if not CONFIG_FILE.exists():
    save_config(DEFAULT_CONFIG)


# ─── API: Images ──────────────────────────────────────────────────

@app.get("/api/images")
def list_images():
    """Return list of image filenames in art/ folder."""
    if not ART_DIR.exists():
        return {"images": []}
    files = sorted([
        f.name for f in ART_DIR.iterdir()
        if f.is_file() and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".gif", ".webp")
    ])
    return {"images": files}


@app.post("/api/images/upload")
async def upload_images(files: List[UploadFile] = File(...)):
    """Upload one or more images to art/ folder."""
    ART_DIR.mkdir(exist_ok=True)
    uploaded = []
    for file in files:
        # Sanitize filename
        filename = file.filename.replace(" ", "_")
        dest = ART_DIR / filename
        with open(dest, "wb") as f:
            shutil.copyfileobj(file.file, f)
        uploaded.append(filename)
    return {"uploaded": uploaded, "total": len(list_images()["images"])}


@app.get("/api/images/{filename}/info")
def image_info(filename: str):
    """Return file size and dimensions for a single image."""
    filepath = ART_DIR / filename
    if not filepath.resolve().parent == ART_DIR.resolve():
        raise HTTPException(status_code=400, detail="Invalid filename")
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    size_bytes = filepath.stat().st_size
    # Try to get dimensions
    width, height = None, None
    try:
        import struct
        with open(filepath, "rb") as f:
            header = f.read(32)
            # PNG
            if header[:8] == b'\x89PNG\r\n\x1a\n':
                w, h = struct.unpack('>II', header[16:24])
                width, height = int(w), int(h)
            # JPEG
            elif header[:2] == b'\xff\xd8':
                f.seek(0)
                data = f.read()
                i = 2
                while i < len(data) - 1:
                    if data[i] == 0xFF:
                        marker = data[i + 1]
                        if marker in (0xC0, 0xC1, 0xC2):
                            height = struct.unpack('>H', data[i+5:i+7])[0]
                            width = struct.unpack('>H', data[i+7:i+9])[0]
                            break
                        elif marker == 0xD9:
                            break
                        elif marker in (0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7, 0xD8, 0x01):
                            i += 2
                        else:
                            seg_len = struct.unpack('>H', data[i+2:i+4])[0]
                            i += 2 + seg_len
                    else:
                        i += 1
    except Exception:
        pass
    return {
        "filename": filename,
        "sizeBytes": size_bytes,
        "width": width,
        "height": height,
    }


@app.delete("/api/images/{filename}")
def delete_image(filename: str):
    """Delete a single image from art/ folder."""
    filepath = ART_DIR / filename
    # Prevent path traversal
    if not filepath.resolve().parent == ART_DIR.resolve():
        raise HTTPException(status_code=400, detail="Invalid filename")
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    filepath.unlink()
    return {"deleted": filename, "total": len(list_images()["images"])}


# ─── API: Cities ──────────────────────────────────────────────────

class CitiesUpdate(BaseModel):
    cities: List[str]


@app.get("/api/cities")
def get_cities():
    cfg = load_config()
    return {"cities": cfg.get("cities", [])}


@app.put("/api/cities")
def update_cities(data: CitiesUpdate):
    cfg = load_config()
    cfg["cities"] = data.cities
    save_config(cfg)
    return {"cities": cfg["cities"]}


# ─── API: Countdown ──────────────────────────────────────────────

class CountdownUpdate(BaseModel):
    countdownDate: str


@app.get("/api/countdown")
def get_countdown():
    cfg = load_config()
    return {"countdownDate": cfg.get("countdownDate", "2027-01-01T00:00:00")}


@app.put("/api/countdown")
def update_countdown(data: CountdownUpdate):
    cfg = load_config()
    cfg["countdownDate"] = data.countdownDate
    save_config(cfg)
    return {"countdownDate": cfg["countdownDate"]}


# ─── API: Visibility ─────────────────────────────────────────────

class VisibilityUpdate(BaseModel):
    countdown: bool
    time: bool
    weather: bool
    overlayPosition: str = "left"


@app.get("/api/visibility")
def get_visibility():
    cfg = load_config()
    vis = cfg.get("visibility", {"countdown": True, "time": True, "weather": True})
    vis.setdefault("overlayPosition", "left")
    return vis


@app.put("/api/visibility")
def update_visibility(data: VisibilityUpdate):
    cfg = load_config()
    cfg["visibility"] = {
        "countdown": data.countdown,
        "time": data.time,
        "weather": data.weather,
        "overlayPosition": data.overlayPosition,
    }
    save_config(cfg)
    return cfg["visibility"]


# ─── Static files (served last so API routes take priority) ───────

# Serve art/ images
app.mount("/art", StaticFiles(directory=str(ART_DIR)), name="art")

# Serve everything else (html, css, js, images/ folder)
app.mount("/", StaticFiles(directory=str(BASE_DIR), html=True), name="static")


# ─── Main ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"Starting server — http://localhost:8080")
    print(f"Art show:  http://localhost:8080/artshow.html")
    print(f"Manager:   http://localhost:8080/manage.html")
    uvicorn.run(app, host="0.0.0.0", port=8080)

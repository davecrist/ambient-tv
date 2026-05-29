# Ambient TV

A collection of lightweight, self-hosted web apps that turn any smart TV with a browser into an ambient display. Point your TV at the server and pick a mood.

## Screenshots

| | |
|---|---|
| ![TV Welcome Screen](screenshots/TV-Welcome-Screen.jpg) | ![Art Show with Weather Overlay](screenshots/Picture-Time-Weather.jpg) |
| *Launcher — TV layout* | *Art Show — time, weather & countdown overlay* |
| ![Mobile Welcome Screen](screenshots/Mobile-Welcome-Screen.jpg) | ![Settings / Manager](screenshots/Settings.jpg) |
| *Launcher — mobile layout* | *Manager — cities, countdown & overlay settings* |

## Apps

**Art Show** — Full-screen slideshow of your own images with a translucent overlay showing the current time, date, a countdown timer, and live weather for multiple cities. Images crossfade on a long interval. Tap the clock to skip to the next image, tap the weather to force a refresh.

**Fireplace** — A fullscreen embedded YouTube fireplace stream. Auto-plays muted, then unmutes when you tap to go fullscreen.

**Rain** — Links out to Rainy Mood for ambient rain sounds.

**Lava Lamp** — A WebGL metaball animation that emulates the classic groovy lamp. Click to cycle palettes (purple / green-yellow / orange); press `+` / `-` to add or remove blobs.

## Manager

A phone-friendly admin interface at `/manage.html` for controlling everything remotely:

- Upload, browse, and delete images (drag & drop, file picker, or paste from clipboard)
- Edit the list of weather cities (format: `City,State,Country`)
- Set the countdown target date and time
- Toggle visibility of the countdown, clock, and weather overlays independently
- Position the overlay on the left or right edge of the screen

Changes propagate to the display within about 2 minutes — no restart needed.

## Setup

Requires Python 3.8+.

```bash
pip install fastapi uvicorn python-multipart
python server.py
```

Or using a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn python-multipart
python server.py
```

The server starts on port 8080. Open `http://<your-ip>:8080` on your TV or any device on the same network.

## Project Structure

```
server.py        FastAPI server — API endpoints + static file serving
config.json      Runtime config (cities, countdown, visibility) — auto-created
index.html       Launcher page
artshow.html     Art slideshow with weather/clock/countdown overlay
manage.html      Remote admin interface
fireplace.html   Fullscreen fireplace stream
lavalamp.html    WebGL lava lamp (metaball shader)
art/             Art images, managed via the admin interface
```

## Notes

- Images in `art/` can be any web-friendly format (JPG, PNG, GIF, WebP).
- The slideshow shuffles randomly on load and rotates every ~47 minutes.
- Weather data comes from Open-Meteo (free, no API key) via OpenStreetMap geocoding.
- The server binds to `0.0.0.0` so it's reachable from other devices on your LAN.

## License

This project is licensed under the [Apache License 2.0](LICENSE).

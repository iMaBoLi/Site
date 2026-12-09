# Site

A free bilingual (Persian / English) collection of simple online tools. The visual direction blends minimal layouts, soft glass surfaces, and subtle gradients.

## Current tool: Image Converter

- Convert images to JPG, PNG, WEBP, BMP, TIFF, or ICO.
- Upload multiple images and convert them in one batch.
- Preview the first selected image before conversion.
- Choose output quality for JPG and WEBP.
- No account or payment required.
- Maximum upload size: 20 MB per image.
- Animated inputs use their first frame.

Input support depends on codecs available in the Pillow build. SVG and HEIC/HEIF are not guaranteed.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000.

## Run with Docker

```bash
docker build -t site-tools .
docker run --rm -p 8000:8000 site-tools
```

Open http://localhost:8000. The image runs as a non-root user and supports Railway's injected `PORT` environment variable.

## Deploy on Railway

Create a Railway project from this GitHub repository and deploy. Railway is configured to build with the included `Dockerfile`; health endpoint: `/health`.

## Privacy and production notes

No login or database is used. Uploads are processed by the server and converted outputs are stored temporarily in `temp/` for download. Old output files are cleaned during later conversion requests. Add scheduled cleanup and persistent/object storage before scaling to multiple instances. Serve production traffic over HTTPS.

## Stack

Fastapi, Pillow, vanilla HTML/CSS/JavaScript, Docker, Railway.

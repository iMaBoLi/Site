# Site

Free bilingual Persian / English online tools with a minimal + glass visual style.

## Image Converter
Convert images to JPG, PNG, WEBP, BMP, TIFF, or ICO. No signup. 20 MB upload limit. Animated images use the first frame. SVG and HEIC/HEIF are not guaranteed.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000.

## Railway
Deploy this GitHub repository on Railway. Configuration is in `railway.toml`; health endpoint: `/health`.

## Stack
FastAPI, Pillow, vanilla HTML/CSS/JavaScript.

No account or database is used. Converted files are temporarily stored in `temp/`; add scheduled cleanup and suitable storage before scaling.
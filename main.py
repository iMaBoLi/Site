from io import BytesIO
from pathlib import Path
import time
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps, UnidentifiedImageError

BASE_DIR = Path(__file__).resolve().parent
TEMP_DIR = BASE_DIR / "temp"
TEMP_DIR.mkdir(exist_ok=True)
MAX_FILE_SIZE = 20 * 1024 * 1024
ALLOWED_OUTPUTS = {"jpg", "png", "webp", "bmp", "tiff", "ico"}
MIME_TYPES = {"jpg":"image/jpeg","png":"image/png","webp":"image/webp","bmp":"image/bmp","tiff":"image/tiff","ico":"image/x-icon"}

app = FastAPI(title="Site — Free Online Tools", version="0.2.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


def cleanup_temp_files():
    cutoff = time.time() - 3600
    for item in TEMP_DIR.iterdir():
        try:
            if item.is_file() and item.stat().st_mtime < cutoff:
                item.unlink(missing_ok=True)
        except OSError:
            pass


def convert_bytes(raw: bytes, output: str, quality: int) -> bytes:
    try:
        image = Image.open(BytesIO(raw))
        image.seek(0)
        image = ImageOps.exif_transpose(image)
        image.load()
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(415, "This file is not a supported image")
    try:
        if output in {"jpg", "bmp"} and image.mode != "RGB":
            if image.mode in {"RGBA", "LA"} or "transparency" in image.info:
                rgba = image.convert("RGBA")
                background = Image.new("RGB", rgba.size, "white")
                background.paste(rgba, mask=rgba.getchannel("A"))
                image = background
            else:
                image = image.convert("RGB")
        elif output == "ico":
            image = image.convert("RGBA")
            image.thumbnail((256, 256))
        options = {}
        if output in {"jpg", "webp"}:
            options["quality"] = max(10, min(100, quality))
        if output == "png":
            options["optimize"] = True
        result = BytesIO()
        image.save(result, format={"jpg":"JPEG","tiff":"TIFF"}.get(output, output.upper()), **options)
        return result.getvalue()
    except (OSError, ValueError):
        raise HTTPException(422, "Could not convert this image to the selected format")
    finally:
        image.close()


@app.get("/")
async def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.2.0"}


@app.post("/api/convert")
async def convert_image(file: UploadFile = File(...), output: str = "webp", quality: int = 85):
    cleanup_temp_files()
    output = output.lower().replace("jpeg", "jpg")
    if output not in ALLOWED_OUTPUTS:
        raise HTTPException(400, "Unsupported output format")
    if not file.filename:
        raise HTTPException(400, "Please choose an image")
    raw = await file.read(MAX_FILE_SIZE + 1)
    if len(raw) > MAX_FILE_SIZE:
        raise HTTPException(413, "Maximum upload size is 20 MB")
    if not raw:
        raise HTTPException(400, "The selected file is empty")
    converted = convert_bytes(raw, output, quality)
    ext = "jpg" if output == "jpg" else output
    name = f"{uuid.uuid4().hex}.{ext}"
    destination = TEMP_DIR / name
    destination.write_bytes(converted)
    return {
        "download_url": f"/api/download/{name}",
        "filename": f"{Path(file.filename).stem or 'image'}.{ext}",
        "size": len(converted),
        "original_size": len(raw),
        "mime": MIME_TYPES[output],
    }


@app.get("/api/download/{name}")
async def download(name: str):
    if Path(name).name != name or not (TEMP_DIR / name).is_file():
        raise HTTPException(404, "Converted file not found")
    return FileResponse(TEMP_DIR / name, filename=name)

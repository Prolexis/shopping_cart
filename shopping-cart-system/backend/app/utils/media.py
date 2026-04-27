import os
import uuid
from PIL import Image
from fastapi import UploadFile
from pathlib import Path

UPLOAD_DIR = Path("static/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

SIZES = {
    "thumbnail": (150, 150),
    "medium": (600, 600),
    "large": (1200, 1200)
}

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

def validate_image(file: UploadFile):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Extensión no permitida: {ext}. Use JPG, PNG o WebP.")
    return ext

async def save_image(file: UploadFile) -> str:
    ext = validate_image(file)
    filename = f"{uuid.uuid4()}{ext}"
    base_path = UPLOAD_DIR / filename
    
    # Guardar original temporalmente
    content = await file.read()
    with open(base_path, "wb") as f:
        f.write(content)
    
    # Procesar tamaños
    img = Image.open(base_path)
    
    # Convertir a RGB si es necesario (para JPEG)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
        
    for name, size in SIZES.items():
        thumb = img.copy()
        thumb.thumbnail(size)
        thumb_filename = f"{name}_{filename}"
        thumb.save(UPLOAD_DIR / thumb_filename, optimize=True, quality=85)
        
    return filename

def get_image_url(filename: str, size: str = "medium") -> str:
    if not filename:
        return None
    return f"/static/uploads/{size}_{filename}"

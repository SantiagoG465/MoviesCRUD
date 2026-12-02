import os
import uuid
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from fastapi import HTTPException, UploadFile

load_dotenv()


def _get_supabase_credentials() -> tuple[Optional[str], Optional[str]]:
    url = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    return url, key


_sb_url, _sb_key = _get_supabase_credentials()
_DEFAULT_BACKEND = "supabase" if (_sb_url and _sb_key) else "local"
STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", _DEFAULT_BACKEND)

_DEFAULT_IMAGES_DIR = "/tmp/images" if os.getenv("VERCEL") else "images"
IMAGES_DIR = Path(os.getenv("IMAGES_DIR", _DEFAULT_IMAGES_DIR))
IMAGES_URL = "/images"

ALLOWED_TYPES = {
    "image/jpeg": "jpeg",
    "image/jpg": "jpg",
    "image/png": "png",
    "image/bmp": "bmp",
    "image/webp": "webp",
    "image/heic": "heic",
}

ALLOWED_FOLDERS = {"movies", "directors"}
MAX_IMAGE_SIZE_MB = 5
MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024

IMAGES_DIR.mkdir(parents=True, exist_ok=True)


def _supabase():
    from supabase import create_client

    url, key = _get_supabase_credentials()
    if not url or not key:
        raise RuntimeError("Missing Supabase credentials (SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY)")
    return create_client(url, key)


def save_image(file: Optional[UploadFile], folder: str) -> Optional[str]:
    if not file or not file.filename:
        return None
    if folder not in ALLOWED_FOLDERS:
        raise HTTPException(status_code=400, detail="Folder not allowed")

    extension = ALLOWED_TYPES.get(file.content_type)
    if not extension:
        raise HTTPException(status_code=415, detail="Unsupported image format")

    content = file.file.read(MAX_IMAGE_SIZE_BYTES + 1)
    if not content:
        return None
    if len(content) > MAX_IMAGE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Image exceeds the maximum allowed size of {MAX_IMAGE_SIZE_MB} MB",
        )

    file_name = f"{folder}_{uuid.uuid4().hex}.{extension}"

    if STORAGE_BACKEND == "supabase":
        bucket = os.getenv("SUPABASE_BUCKET", "movies-media")
        path = f"{folder}/{file_name}"
        client = _supabase()
        try:
            client.storage.from_(bucket).upload(path, content, {"content_type": file.content_type})
        except Exception:
            try:
                client.storage.create_bucket(bucket, options={"public": True})
                client.storage.from_(bucket).upload(path, content, {"content_type": file.content_type})
            except Exception as upload_err:
                raise HTTPException(status_code=502, detail=f"Error subiendo imagen a Supabase: {upload_err}")
        return client.storage.from_(bucket).get_public_url(path)

    folder_path = IMAGES_DIR / folder
    folder_path.mkdir(parents=True, exist_ok=True)
    (folder_path / file_name).write_bytes(content)

    return f"{IMAGES_URL}/{folder}/{file_name}"

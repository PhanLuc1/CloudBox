import os
import uuid
from app.configs.config import UPLOAD_DIR, THUMBNAIL_DIR

class LocalStorageService:
    def save_file(self, content: bytes, filename: str) -> str:
        ext = os.path.splitext(filename)[1]
        unique_name = f"{uuid.uuid4().hex}{ext}"
        path = os.path.join(UPLOAD_DIR, unique_name)

        with open(path, "wb") as f:
            f.write(content)

        return f"/data/uploads/{unique_name}"

    def save_thumbnail(self, content: bytes, filename: str) -> str:
        ext = os.path.splitext(filename)[1]
        unique_name = f"thumb_{uuid.uuid4().hex}{ext}"
        path = os.path.join(THUMBNAIL_DIR, unique_name)

        with open(path, "wb") as f:
            f.write(content)

        return f"/data/thumbnails/{unique_name}"

    def delete_file(self, file_url: str):
        path = file_url.replace("/data", "")
        if os.path.exists(path):
            os.remove(path)

local_storage = LocalStorageService()

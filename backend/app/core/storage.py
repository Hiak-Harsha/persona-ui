import hashlib
import uuid
from pathlib import Path
from typing import Protocol

from app.core.config import get_settings

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
MAX_UPLOAD_BYTES = 15 * 1024 * 1024  # 15 MB


class StorageBackend(Protocol):
    def save_bytes(self, user_id: str, filename: str, data: bytes) -> tuple[str, str]:
        """Save bytes and return (storage_key, sha256_hex)."""
        ...

    def read_bytes(self, storage_key: str) -> bytes:
        ...

    def delete(self, storage_key: str) -> None:
        ...


class LocalStorageBackend:
    def __init__(self, base_dir: str | Path):
        self.base_dir = Path(base_dir).resolve()
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _safe_path(self, storage_key: str) -> Path:
        target = (self.base_dir / storage_key).resolve()
        if not str(target).startswith(str(self.base_dir)):
            raise ValueError("Invalid storage key path traversal attempt.")
        return target

    def save_bytes(self, user_id: str, filename: str, data: bytes) -> tuple[str, str]:
        if len(data) > MAX_UPLOAD_BYTES:
            raise ValueError(f"File exceeds maximum allowed size of {MAX_UPLOAD_BYTES} bytes.")
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            raise ValueError(f"Unsupported file extension '{ext}'. Allowed: {sorted(ALLOWED_IMAGE_EXTENSIONS)}")
        sha256 = hashlib.sha256(data).hexdigest()
        storage_key = f"{user_id}/{uuid.uuid4().hex}{ext}"
        target = self._safe_path(storage_key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return storage_key, sha256

    def read_bytes(self, storage_key: str) -> bytes:
        target = self._safe_path(storage_key)
        if not target.exists():
            raise FileNotFoundError(f"Asset not found: {storage_key}")
        return target.read_bytes()

    def delete(self, storage_key: str) -> None:
        target = self._safe_path(storage_key)
        if target.exists():
            target.unlink()


def get_storage() -> LocalStorageBackend:
    settings = get_settings()
    return LocalStorageBackend(settings.LOCAL_STORAGE_PATH)

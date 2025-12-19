import mimetypes
from typing import Optional


def get_file_type(mime_type: str) -> str:
    """Determine file type from MIME type"""
    if mime_type.startswith("image/"):
        return "image"
    elif mime_type.startswith("video/"):
        return "video"
    elif mime_type.startswith("audio/"):
        return "audio"
    elif mime_type in [
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ]:
        return "document"
    else:
        return "other"


def get_mime_type(filename: str) -> str:
    """Get MIME type from filename"""
    mime_type, _ = mimetypes.guess_type(filename)
    return mime_type or "application/octet-stream"


def format_file_size(size_bytes: int) -> str:
    """Format file size in human readable format"""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def bytes_to_mb(size_bytes: int) -> float:
    """Convert bytes to megabytes"""
    return size_bytes / (1024 * 1024)


def mb_to_bytes(size_mb: int) -> int:
    """Convert megabytes to bytes"""
    return size_mb * 1024 * 1024


def gb_to_bytes(size_gb: int) -> int:
    """Convert gigabytes to bytes"""
    return size_gb * 1024 * 1024 * 1024

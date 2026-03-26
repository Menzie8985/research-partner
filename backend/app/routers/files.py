import re
import uuid
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.deps import CurrentUser
from app.models import FileAsset
from app.schemas import FileUploadOut
from app.services.file_extract import extract_text

router = APIRouter(tags=["files"])

UPLOAD_ROOT = Path(__file__).resolve().parent.parent.parent / "data" / "uploads"


def _safe_name(name: str) -> str:
    base = Path(name).name
    return re.sub(r"[^a-zA-Z0-9._\-\u4e00-\u9fff]+", "_", base)[:180] or "file"


@router.post("/uploads", response_model=FileUploadOut)
async def upload_file(
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
    file: UploadFile = File(...),
):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in settings.allowed_upload_ext:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型：{suffix}，允许：{', '.join(sorted(settings.allowed_upload_ext))}",
        )
    uid_dir = UPLOAD_ROOT / user.id
    uid_dir.mkdir(parents=True, exist_ok=True)
    stored = f"{uuid.uuid4().hex}_{_safe_name(file.filename or 'file')}"
    dest = uid_dir / stored

    size = 0
    try:
        with dest.open("wb") as out:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > settings.upload_max_bytes:
                    dest.unlink(missing_ok=True)
                    raise HTTPException(status_code=400, detail="文件超过大小限制")
                out.write(chunk)
    except HTTPException:
        raise
    except Exception as e:
        dest.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"保存失败：{e!s}") from e

    mime = file.content_type or "application/octet-stream"
    excerpt = extract_text(dest, mime, file.filename or "")
    fa = FileAsset(
        user_id=user.id,
        original_name=file.filename or stored,
        stored_name=dest.relative_to(UPLOAD_ROOT).as_posix(),
        mime_type=mime,
        size_bytes=size,
        text_excerpt=excerpt,
    )
    db.add(fa)
    db.commit()
    db.refresh(fa)
    return FileUploadOut(
        id=fa.id,
        original_name=fa.original_name,
        size_bytes=fa.size_bytes,
        text_excerpt=fa.text_excerpt,
        mime_type=fa.mime_type,
    )


@router.get("/uploads/{file_id}/download")
def download_file(
    file_id: str,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    fa = db.get(FileAsset, file_id)
    if not fa or fa.user_id != user.id:
        raise HTTPException(status_code=404, detail="文件不存在")
    path = UPLOAD_ROOT / fa.stored_name
    if not path.is_file():
        raise HTTPException(status_code=404, detail="文件已丢失")
    return FileResponse(
        path,
        filename=fa.original_name,
        media_type=fa.mime_type or "application/octet-stream",
    )

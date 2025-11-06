import os
import shutil
from pathlib import Path

from fastapi import HTTPException, status

from app.models import Upload, User, UserRole
from app.utils.serializers import serialize_user

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def ensure_admin(user):
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required.",
        )


def save_csv(db, file):
    filename = os.path.basename(file.filename or "")
    if not filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV files are allowed.",
        )

    target = UPLOAD_DIR / filename
    base = target.stem
    suffix = target.suffix
    counter = 1
    while target.exists():
        target = UPLOAD_DIR / f"{base}_{counter}{suffix}"
        counter += 1

    with target.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    record = Upload(filename=filename, file_path=str(target))
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def list_other_users(db, current_user):
    rows = (
        db.query(User)
        .filter(User.id != current_user.id)
        .order_by(User.created_at.asc())
        .all()
    )
    return [serialize_user(row) for row in rows]


def remove_user(db, target_id, current_user):
    target = db.query(User).filter(User.id == target_id).first()
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )
    if target.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot delete your own account.",
        )

    db.delete(target)
    db.commit()
    return target_id

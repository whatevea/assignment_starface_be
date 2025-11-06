from fastapi import APIRouter, Depends, File, UploadFile

from app.controllers.admin_controller import (
    ensure_admin,
    list_other_users,
    remove_user,
    save_csv,
)
from app.utils.deps import get_current_user, get_db_session
from app.utils.serializers import serialize_upload

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/upload")
def upload_csv(
    file: UploadFile = File(...),
    db=Depends(get_db_session),
    current_user=Depends(get_current_user),
):
    ensure_admin(current_user)
    record = save_csv(db, file)
    return serialize_upload(record)


@router.get("/users")
def list_users(
    db=Depends(get_db_session),
    current_user=Depends(get_current_user),
):
    ensure_admin(current_user)
    return list_other_users(db, current_user)


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db=Depends(get_db_session),
    current_user=Depends(get_current_user),
):
    ensure_admin(current_user)
    removed_id = remove_user(db, user_id, current_user)
    return {"deleted": removed_id}

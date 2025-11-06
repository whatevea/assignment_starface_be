from fastapi import APIRouter, Depends

from app.controllers.upload_controller import get_upload_content, list_uploads
from app.utils.deps import get_current_user, get_db_session

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.get("")
def fetch_uploads(
    db=Depends(get_db_session),
    _current_user=Depends(get_current_user),
):
    return list_uploads(db)


@router.get("/{upload_id}/content")
def fetch_upload_content(
    upload_id: int,
    db=Depends(get_db_session),
    _current_user=Depends(get_current_user),
):
    return get_upload_content(db, upload_id)

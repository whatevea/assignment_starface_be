from fastapi import APIRouter, Depends, status

from app.controllers.auth_controller import login_user, register_user

from app.utils.deps import get_db_session
from app.utils.serializers import serialize_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(payload: dict, db=Depends(get_db_session)):
    user = register_user(db, payload)
    return serialize_user(user)


@router.post("/login")
def login(payload: dict, db=Depends(get_db_session)):
    return login_user(db, payload)

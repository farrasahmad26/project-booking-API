from app.core.auth import get_current_user
from app.core.authorization import require_role
from app.models.user import User
from app.schemas.user import UserResponse
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user


@router.get("/admin-only")
def admin_only(current_user: User = Depends(require_role("admin"))):
    return {"message": "Welcome Admin!", "user": current_user.name}

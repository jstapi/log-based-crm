# app/api/v1/endpoints/auth.py
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from app.api.deps import get_uow, get_current_user
from app.db.uow import UnitOfWork
from app.models import User
from app.schemas.auth import (
    RegisterRequest, TokenResponse, RefreshRequest,
    ForgotPasswordRequest, ForgotPasswordResetRequest, VerifyEmailRequest, ChangePasswordRequest
)
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest,
    uow: UnitOfWork = Depends(get_uow),
):
    service = AuthService(uow)
    await service.register(body.email, body.password, body.full_name)
    return {"detail": "Registration successful. Please verify your email."}

@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    uow: UnitOfWork = Depends(get_uow),
):
    service = AuthService(uow)
    tokens = await service.login(form_data.username, form_data.password)
    return tokens

@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    body: RefreshRequest,
    uow: UnitOfWork = Depends(get_uow),
):
    service = AuthService(uow)
    tokens = await service.refresh_tokens(body.refresh_token)
    return tokens

@router.post("/verify-email")
async def verify_email(
    body: VerifyEmailRequest,
    uow: UnitOfWork = Depends(get_uow),
):
    service = AuthService(uow)
    await service.verify_email(body.token)
    return {"detail": "Email verified successfully."}

@router.post("/forgot-password")
async def forgot_password(
    body: ForgotPasswordRequest,
    uow: UnitOfWork = Depends(get_uow),
):
    service = AuthService(uow)
    await service.forgot_password(body.email)
    return {"detail": "If the email exists, a reset link has been sent."}

@router.post("/reset-password")
async def reset_password(
    body: ForgotPasswordResetRequest,
    uow: UnitOfWork = Depends(get_uow),
):
    service = AuthService(uow)
    await service.reset_password(body.token, body.new_password)
    return {"detail": "Password reset successfully."}

@router.post("/change-password")
async def change_password(
    body: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    uow: UnitOfWork = Depends(get_uow),
):
    service = AuthService(uow)
    await service.change_password(current_user.id, body.old_password, body.new_password)
    return {"detail": "Password changed successfully."}

@router.post("/logout")
async def logout(
    body: RefreshRequest,
    uow: UnitOfWork = Depends(get_uow),
):
    service = AuthService(uow)
    await service.logout(body.refresh_token)
    return {"detail": "Logged out successfully."}

@router.get("/me")
async def read_users_me(current_user: User = Depends(get_current_user)):
    return {"id": str(current_user.id), "email": current_user.email, "role": current_user.role}
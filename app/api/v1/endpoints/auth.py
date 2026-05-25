from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, get_current_user
from app.schemas.auth import (
    RegisterRequest, TokenResponse, RefreshRequest,
    ForgotPasswordRequest, ResetPasswordRequest, VerifyEmailRequest
)
from app.services.auth import AuthService
from app.repositories.user import UserRepository
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.verification_token import VerificationTokenRepository
from app.core.rate_limit import limiter

router = APIRouter(prefix="/auth", tags=["auth"])

def get_auth_service(session: AsyncSession = Depends(get_db)):
    return AuthService(
        session,
        UserRepository(session),
        RefreshTokenRepository(session),
        VerificationTokenRepository(session),
    )

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest,
    service: AuthService = Depends(get_auth_service),
):
    await service.register(body.email, body.password, body.full_name)
    return {"detail": "Registration successful. Please verify your email."}

@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    service: AuthService = Depends(get_auth_service),
):
    tokens = await service.login(form_data.username, form_data.password)
    return tokens

@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    body: RefreshRequest,
    service: AuthService = Depends(get_auth_service),
):
    tokens = await service.refresh_tokens(body.refresh_token)
    return tokens

@router.post("/verify-email")
async def verify_email(
    body: VerifyEmailRequest,
    service: AuthService = Depends(get_auth_service),
):
    await service.verify_email(body.token)
    return {"detail": "Email verified successfully."}

@router.post("/forgot-password")
async def forgot_password(
    body: ForgotPasswordRequest,
    service: AuthService = Depends(get_auth_service),
):
    await service.forgot_password(body.email)
    return {"detail": "If the email exists, a reset link has been sent."}

@router.post("/reset-password")
async def reset_password(
    body: ResetPasswordRequest,
    service: AuthService = Depends(get_auth_service),
):
    await service.reset_password(body.token, body.new_password)
    return {"detail": "Password reset successfully."}

@router.post("/logout")
async def logout(
    body: RefreshRequest,
    service: AuthService = Depends(get_auth_service),
):
    await service.logout(body.refresh_token)
    return {"detail": "Logged out successfully."}

@router.get("/me")
async def read_users_me(current_user = Depends(get_current_user)):
    return {"id": str(current_user.id), "email": current_user.email, "role": current_user.role}
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import (
    hash_password, verify_password,
    create_access_token, generate_refresh_token, hash_token, verify_token_hash,
    generate_verification_token, generate_token_family
)
from app.config import settings
from app.core.exceptions import (
    InvalidCredentialsException, AccountLockedException, AccountInactiveException,
    TokenReuseException, InvalidTokenException, UserAlreadyExistsException
)
from app.models.user import User
from app.repositories.user import UserRepository
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.verification_token import VerificationTokenRepository
from app.tasks.email import send_verification_email, send_password_reset_email

import hashlib

class AuthService:
    def __init__(
            self,
            session: AsyncSession,
            user_repo: UserRepository,
            refresh_token_repo: RefreshTokenRepository,
            verification_token_repo: VerificationTokenRepository,
    ):
        self.session = session
        self.user_repo = user_repo
        self.refresh_token_repo = refresh_token_repo
        self.verification_token_repo = verification_token_repo

    async def register(self, email: str, password: str, full_name: str = "") -> User:
        # Check uniqueness
        existing = await self.user_repo.get_by_email(email)
        if existing:
            raise UserAlreadyExistsException("A user with this email already exists")

        user = await self.user_repo.create_user({
            "email": email,
            "hashed_password": hash_password(password),
            "full_name": full_name,
            "is_active": False,  # email verification required
        })

        # Create verification token (store hash)
        raw_token = generate_verification_token()
        token_hash = hash_token(raw_token)
        expires = datetime.now(timezone.utc) + timedelta(hours=settings.EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS)
        await self.verification_token_repo.create({
            "user_id": user.id,
            "token_hash": token_hash,
            "type": "email_verification",
            "expires_at": expires,
        })
        await self.session.flush()  # Ensure token is in DB before task
        await self.session.commit()

        # Send email asynchronously
        send_verification_email.delay(email, raw_token)
        return user

    async def login(self, email: str, password: str) -> dict:
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise InvalidCredentialsException("Invalid email or password")

        # Check account lockout
        if user.locked_until and user.locked_until > datetime.now(timezone.utc):
            raise AccountLockedException("Account is temporarily locked. Try again later.")

        # Verify password
        if not verify_password(password, user.hashed_password):
            # Increment failed attempts
            attempts = user.failed_login_attempts + 1
            if attempts >= settings.MAX_FAILED_LOGIN_ATTEMPTS:
                lock_until = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCOUNT_LOCKOUT_MINUTES)
                await self.user_repo.lock_account(user, lock_until)
                raise AccountLockedException("Account locked due to too many failed attempts.")
            else:
                await self.user_repo.update_failed_attempts(user, attempts)
            raise InvalidCredentialsException("Invalid email or password")

        # Success: reset failed attempts
        if user.failed_login_attempts > 0:
            await self.user_repo.update_failed_attempts(user, 0)

        if not user.is_active:
            raise AccountInactiveException("Account not verified. Check your email.")

        # Generate token pair

        family = generate_token_family()

        return await self._create_token_pair(user, family)

    async def refresh_tokens(self, old_refresh_token: str) -> dict:
        token_hash = hash_token(old_refresh_token)
        stored_token = await self.refresh_token_repo.get_by_token_hash(token_hash)

        if not stored_token or stored_token.is_revoked or stored_token.expires_at < datetime.now(timezone.utc):
            raise InvalidTokenException("Invalid refresh token")

        # Reuse detection: if token was already used (i.e., someone is trying to replay)
        # Our design: tokens are never deleted, only revoked. So we check if it's revoked.
        # Here if we are using rotation, the token should be revoked after first use.
        # Since it's not yet revoked, this is the first use -> revoke it and issue new one.
        # However, if a stolen token is used *after* the legitimate user used the old one,
        # the old one will be revoked. A subsequent attempt with the old token will fail.
        # But to detect reuse: we need to keep track of the token family.
        # If we see that a token from a family is used *after* a newer token was issued,
        # it indicates a theft. We will invalidate the whole family.
        # For simplicity, we'll implement basic rotation without family reuse detection.
        # Advanced: see notes below.

        user = await self.user_repo.get_by_id(stored_token.user_id)
        if not user or not user.is_active:
            raise InvalidTokenException("User inactive")

        # Revoke current token
        await self.refresh_token_repo.revoke_token(stored_token)

        family = generate_token_family()

        await self.session.commit()
        # Issue new pair (rotate)
        return await self._create_token_pair(user, family)

    async def _create_token_pair(self, user: User, family: str) -> dict:
        access_token = create_access_token(user.id, user.role)
        refresh_token_raw = secrets.token_urlsafe(64)
        refresh_token_hash = hash_token(refresh_token_raw)

        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        await self.refresh_token_repo.save_token(
            user.id, refresh_token_hash, family, expires_at
        )
        return {
            "access_token": access_token,
            "refresh_token": refresh_token_raw,
            "token_type": "bearer",
        }

    async def verify_email(self, token: str) -> None:
        token_hash = hash_token(token)
        stored = await self.verification_token_repo.get_by_token_hash_and_type(token_hash, "email_verification")
        if not stored or stored.is_used or stored.expires_at < datetime.now(timezone.utc):
            raise InvalidTokenException("Invalid or expired verification token")

        user = await self.user_repo.get_by_id(stored.user_id)
        await self.user_repo.activate_user(user)
        stored.is_used = True
        await self.session.flush()
        await self.session.commit()

    async def forgot_password(self, email: str) -> None:
        # No user enumeration: always return success
        user = await self.user_repo.get_by_email(email)
        if not user:
            return

        raw_token = generate_verification_token()
        token_hash = hash_token(raw_token)
        expires = datetime.now(timezone.utc) + timedelta(hours=settings.PASSWORD_RESET_TOKEN_EXPIRE_HOURS)
        await self.verification_token_repo.create({
            "user_id": user.id,
            "token_hash": token_hash,
            "type": "password_reset",
            "expires_at": expires,
        })
        await self.session.flush()
        await self.session.commit()
        send_password_reset_email.delay(email, raw_token)

    async def reset_password(self, token: str, new_password: str) -> None:
        token_hash = hash_token(token)
        stored = await self.verification_token_repo.get_by_token_hash_and_type(token_hash, "password_reset")
        if not stored or stored.is_used or stored.expires_at < datetime.now(timezone.utc):
            raise InvalidTokenException("Invalid or expired reset token")

        user = await self.user_repo.get_by_id(stored.user_id)
        user.hashed_password = hash_password(new_password)
        stored.is_used = True

        # Invalidate all existing refresh tokens for this user (force logout all devices)
        await self.refresh_token_repo.revoke_all_for_user(user.id)

        await self.session.flush()
        await self.session.commit()

    async def logout(self, refresh_token: str) -> None:
        token_hash = hash_token(refresh_token)
        stored = await self.refresh_token_repo.get_by_token_hash(token_hash)
        if stored:
            await self.refresh_token_repo.revoke_token(stored)
            await self.session.commit()
# app/services/auth.py
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from app.config import settings
from app.core.exceptions import (
    InvalidCredentialsException,
    AccountLockedException,
    AccountInactiveException,
    TokenReuseException,
    InvalidTokenException,
    UserAlreadyExistsException,
)
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    hash_token,
    generate_verification_token,
    generate_token_family,
)
from app.db.uow import UnitOfWork
from app.models.user import User
from app.tasks.email import send_verification_email, send_password_reset_email


class AuthService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def register(self, email: str, password: str, full_name: str = "") -> User:
        existing = await self.uow.users.get_by_email(email)
        if existing:
            raise UserAlreadyExistsException("A user with this email already exists")

        user = await self.uow.users.create_user(
            {
                "email": email,
                "hashed_password": hash_password(password),
                "full_name": full_name,
                "is_active": False,
            }
        )

        raw_token = generate_verification_token()
        token_hash = hash_token(raw_token)
        expires = datetime.now(timezone.utc) + timedelta(
            hours=settings.EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS
        )
        await self.uow.verification_tokens.create(
            {
                "user_id": user.id,
                "token_hash": token_hash,
                "type": "email_verification",
                "expires_at": expires,
            }
        )

        send_verification_email.delay(email, raw_token)
        return user

    async def login(self, email: str, password: str) -> dict:
        user = await self.uow.users.get_by_email(email)
        if not user:
            raise InvalidCredentialsException("Invalid email or password")

        if user.locked_until and user.locked_until > datetime.now(timezone.utc):
            raise AccountLockedException(
                "Account is temporarily locked. Try again later."
            )

        if not verify_password(password, user.hashed_password):
            attempts = user.failed_login_attempts + 1
            if attempts >= settings.MAX_FAILED_LOGIN_ATTEMPTS:
                lock_until = datetime.now(timezone.utc) + timedelta(
                    minutes=settings.ACCOUNT_LOCKOUT_MINUTES
                )
                await self.uow.users.lock_account(user, lock_until)
                raise AccountLockedException(
                    "Account locked due to too many failed attempts."
                )
            else:
                await self.uow.users.update_failed_attempts(user, attempts)
            raise InvalidCredentialsException("Invalid email or password")

        if user.failed_login_attempts > 0:
            await self.uow.users.update_failed_attempts(user, 0)

        if not user.is_active:
            raise AccountInactiveException(
                "Account not verified. Check your email."
            )

        family = generate_token_family()
        return await self._create_token_pair(user, family)

    async def refresh_tokens(self, old_refresh_token: str) -> dict:
        token_hash = hash_token(old_refresh_token)
        stored_token = await self.uow.refresh_tokens.get_by_token_hash(token_hash)

        if (
            not stored_token
            or stored_token.is_revoked
            or stored_token.expires_at < datetime.now(timezone.utc)
        ):
            raise InvalidTokenException("Invalid or expired refresh token")

        latest_version = await self.uow.refresh_tokens.get_latest_version_in_family(
            stored_token.family
        )
        if latest_version is None or stored_token.version < latest_version:
            await self.uow.refresh_tokens.revoke_family(stored_token.family)
            raise TokenReuseException(
                "Refresh token reuse detected – session invalidated"
            )

        await self.uow.refresh_tokens.revoke_token(stored_token)

        user = await self.uow.users.get_by_id(stored_token.user_id)
        if not user or not user.is_active:
            raise InvalidTokenException("User inactive")

        family = stored_token.family
        new_version = stored_token.version + 1
        return await self._create_token_pair(user, family, new_version)

    async def _create_token_pair(
        self, user: User, family: str, version: int = 1
    ) -> dict:
        access_token = create_access_token(user.id, user.role)
        refresh_token_raw = secrets.token_urlsafe(64)
        refresh_token_hash = hash_token(refresh_token_raw)

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        await self.uow.refresh_tokens.save_token(
            user.id, refresh_token_hash, family, expires_at, version
        )
        return {
            "access_token": access_token,
            "refresh_token": refresh_token_raw,
            "token_type": "bearer",
        }

    async def verify_email(self, token: str) -> None:
        token_hash = hash_token(token)
        stored = await self.uow.verification_tokens.get_by_token_hash_and_type(
            token_hash, "email_verification"
        )
        if (
            not stored
            or stored.is_used
            or stored.expires_at < datetime.now(timezone.utc)
        ):
            raise InvalidTokenException("Invalid or expired verification token")

        user = await self.uow.users.get_by_id(stored.user_id)
        await self.uow.users.activate_user(user)
        stored.is_used = True

    async def forgot_password(self, email: str) -> None:
        user = await self.uow.users.get_by_email(email)
        if not user:
            return

        raw_token = generate_verification_token()
        token_hash = hash_token(raw_token)
        expires = datetime.now(timezone.utc) + timedelta(
            hours=settings.PASSWORD_RESET_TOKEN_EXPIRE_HOURS
        )
        await self.uow.verification_tokens.create(
            {
                "user_id": user.id,
                "token_hash": token_hash,
                "type": "password_reset",
                "expires_at": expires,
            }
        )
        send_password_reset_email.delay(email, raw_token)

    async def reset_password(self, token: str, new_password: str) -> None:
        token_hash = hash_token(token)
        stored = await self.uow.verification_tokens.get_by_token_hash_and_type(
            token_hash, "password_reset"
        )
        if (
            not stored
            or stored.is_used
            or stored.expires_at < datetime.now(timezone.utc)
        ):
            raise InvalidTokenException("Invalid or expired reset token")

        user = await self.uow.users.get_by_id(stored.user_id)
        user.hashed_password = hash_password(new_password)
        stored.is_used = True
        await self.uow.refresh_tokens.revoke_all_for_user(user.id)

    async def change_password(
        self, user_id: uuid.UUID, old_password: str, new_password: str
    ) -> None:
        user = await self.uow.users.get_by_id(user_id)
        if not user or not verify_password(old_password, user.hashed_password):
            raise InvalidCredentialsException("Old password is incorrect")
        user.hashed_password = hash_password(new_password)
        await self.uow.refresh_tokens.revoke_all_for_user(user.id)

    async def logout(self, refresh_token: str) -> None:
        token_hash = hash_token(refresh_token)
        stored = await self.uow.refresh_tokens.get_by_token_hash(token_hash)
        if stored:
            await self.uow.refresh_tokens.revoke_token(stored)
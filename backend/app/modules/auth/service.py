import secrets
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.modules.auth.exceptions import (
    InvalidCredentialsError,
    InvalidRefreshTokenError,
    UsernameAlreadyExistsError,
)
from app.modules.auth.models import Users
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import LoginResponse, UserResponse


class AuthService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = AuthRepository(session)
        self.password_hasher = PasswordHash.recommended()

    @staticmethod
    def _create_token(
        user: Users,
        expires_at: datetime,
        token_type: str,
    ) -> str:
        return jwt.encode(
            {
                "sub": str(user.id),
                "username": user.username,
                "type": token_type,
                "exp": expires_at,
            },
            settings.auth.jwt_secret_key,
            algorithm=settings.auth.jwt_algorithm,
        )

    def _create_access_token(self, user: Users) -> str:
        return self._create_token(
            user,
            datetime.now(timezone.utc)
            + timedelta(minutes=settings.auth.access_token_expire_minutes),
            "access",
        )

    def _create_refresh_token(self, user: Users) -> str:
        return self._create_token(
            user,
            datetime.now(timezone.utc)
            + timedelta(days=settings.auth.refresh_token_expire_days),
            "refresh",
        )

    def _build_login_response(self, user: Users) -> LoginResponse:
        return LoginResponse(
            access_token=self._create_access_token(user),
            refresh_token=self._create_refresh_token(user),
            user=UserResponse.model_validate(user),
        )

    """注册用户。"""
    async def register(
        self,
        username: str,
        password: str,
        email: str,
    ) -> Users:
        try:
            # 1. 校验用户名是否重复
            if await self.repository.find_by_username(username) is not None:
                raise UsernameAlreadyExistsError

            # 2. 使用 Argon2 对密码进行哈希，数据库中不保存明文密码
            password_hash = self.password_hasher.hash(password)

            # 3. 未提供展示名称时，使用“用户”加六位随机数字
            display_name = f"用户{secrets.randbelow(1_000_000):06d}"

            # 4. 创建用户并提交事务
            user = await self.repository.register(
                username=username,
                password_hash=password_hash,
                email=email,
                display_name=display_name,
            )
            await self.session.commit()
            return user
        except Exception:
            # 出现异常就回滚事务
            await self.session.rollback()
            raise

    """校验登录凭据并返回访问令牌、刷新令牌和用户信息。"""
    async def login(
        self,
        username: str,
        password: str,
    ) -> LoginResponse:
        # 1. 根据用户名查找用户
        user = await self.repository.find_by_username(username)

        # 2. 统一处理用户不存在和密码错误，避免暴露账户是否存在
        if user is None or not self.password_hasher.verify(
            password,
            user.password_hash,
        ):
            raise InvalidCredentialsError

        # 3. 签发访问令牌和刷新令牌
        return self._build_login_response(user)

    async def refresh(self, refresh_token: str) -> LoginResponse:
        """校验刷新令牌并轮换一组新的令牌。"""
        try:
            payload = jwt.decode(
                refresh_token,
                settings.auth.jwt_secret_key,
                algorithms=[settings.auth.jwt_algorithm],
            )
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError) as exc:
            raise InvalidRefreshTokenError from exc

        if payload.get("type") != "refresh":
            raise InvalidRefreshTokenError

        try:
            user_id = int(payload["sub"])
        except (KeyError, TypeError, ValueError) as exc:
            raise InvalidRefreshTokenError from exc

        user = await self.repository.find_by_id(user_id)
        if user is None or user.status != "active":
            raise InvalidRefreshTokenError

        return self._build_login_response(user)

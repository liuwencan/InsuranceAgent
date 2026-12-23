import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.infra.database import get_session
from app.modules.auth.repository import AuthRepository

bearer_scheme = HTTPBearer(auto_error=False)

async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_session),
):
    """
    获取当前登录用户, 用于校验用户是否登录
    :param credentials: HTTPAuthorizationCredentials(
                            scheme="Bearer",
                            credentials="abc123(token值)",
                        )
    :param session: 数据库会话
    :return:
    """

    # 1. 如果没有登录, 就返回统一的错误给前端
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="请先登录",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        # 2. 解析并验证JWT
        payload = jwt.decode(
            credentials.credentials, # token值
            settings.auth.jwt_secret_key, # 密钥
            algorithms=[settings.auth.jwt_algorithm], # 加密算法
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="登录已过期或 token 无效",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. 判断登录是否成功
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的访问 token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        # 4. 从JWT的自定义Pyload部分解析出自定义信息 - userId
        user_id = int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的用户信息",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 5. 查找用户, 判断用户状态是否正确
    user = await AuthRepository(session).find_by_id(user_id)

    if user is None or user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或账户已停用",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user
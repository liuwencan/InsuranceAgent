from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models import Users


class AuthRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    """根据用户名查询用户，判断用户名是否重复。"""
    async def find_by_username(
        self,
        username: str,
    ) -> Users | None:
        return await self.session.scalar(
            select(Users).where(Users.username == username)
        )

    async def find_by_id(self, user_id: int) -> Users | None:
        return await self.session.scalar(
            select(Users).where(Users.id == user_id)
        )

    """注册用户并返回已生成主键的用户实体。"""
    async def register(
        self,
        username: str,
        password_hash: str,
        email: str,
        display_name: str,
    ) -> Users:
        user = Users(
            username=username,
            password_hash=password_hash,
            email=email,
            display_name=display_name,
        )
        self.session.add(user)
        await self.session.flush()
        return user

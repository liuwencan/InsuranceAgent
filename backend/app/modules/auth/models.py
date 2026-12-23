from sqlalchemy import BigInteger, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.common.models import Base, CreateAtMixin, UpdateAtMixin


class Users(Base, CreateAtMixin, UpdateAtMixin):
    """保险商城用户账户"""

    __tablename__ = "users"
    __table_args__ = {"comment": "保险商城用户账户"}

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        comment="用户主键",
    )
    username: Mapped[str] = mapped_column(
        String(80),
        unique=True,
        comment="登录用户名",
    )
    email: Mapped[str] = mapped_column(
        String(160),
        unique=True,
        comment="用户邮箱",
    )
    password_hash: Mapped[str] = mapped_column(
        String(255),
        comment="加密后的登录密码",
    )
    display_name: Mapped[str | None] = mapped_column(
        String(100),
        comment="用户展示名称",
    )
    status: Mapped[str] = mapped_column(
        String(30),
        default="active",
        server_default=text("'active'"),
        comment="账户状态",
    )

from pydantic import BaseModel, ConfigDict


class RegisterRequest(BaseModel):
    """用户注册请求。"""

    username: str
    password: str
    email: str


class LoginRequest(BaseModel):
    """用户登录请求。"""

    username: str
    password: str


class RefreshTokenRequest(BaseModel):
    """刷新访问令牌请求。"""

    refresh_token: str


class UserResponse(BaseModel):
    """登录响应中的用户信息。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    display_name: str | None = None


class LoginResponse(BaseModel):
    """用户登录响应。"""

    access_token: str
    refresh_token: str
    user: UserResponse

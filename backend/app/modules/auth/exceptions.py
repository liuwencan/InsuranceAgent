from app.core.exceptions import ApplicationError


class UsernameAlreadyExistsError(ApplicationError):
    """用户名已被注册。"""

    status_code = 409
    code = "USERNAME_ALREADY_EXISTS"
    message = "用户名已存在"


class InvalidCredentialsError(ApplicationError):
    """用户名或密码不正确。"""

    status_code = 401
    code = "INVALID_CREDENTIALS"
    message = "用户名或密码错误"


class InvalidRefreshTokenError(ApplicationError):
    """刷新令牌无效或已过期。"""

    status_code = 401
    code = "INVALID_REFRESH_TOKEN"
    message = "刷新令牌无效或已过期"

class AppError(Exception):
    status_code = 400
    detail = "An error occurred"

    def __init__(self, detail: str | None = None):
        super().__init__(detail or self.detail)
        if detail:
            self.detail = detail


class EmailAlreadyRegisteredError(AppError):
    status_code = 409
    detail = "Email is already registered"


class InvalidCredentialsError(AppError):
    status_code = 401
    detail = "Invalid email or password"


class InvalidRefreshTokenError(AppError):
    status_code = 401
    detail = "Invalid or expired refresh token"


class NotFoundError(AppError):
    status_code = 404
    detail = "Resource not found"


class ForbiddenError(AppError):
    status_code = 403
    detail = "You do not have access to this resource"

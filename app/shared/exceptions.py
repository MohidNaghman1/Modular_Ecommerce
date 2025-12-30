from fastapi import HTTPException, status

class AppException(HTTPException):
    def __init__(self, message: str = "Application error", status_code: int = 400, data=None):
        super().__init__(status_code=status_code, detail={"message": message, "data": data})

class NotFoundException(AppException):
    def __init__(self, message: str = "Resource not found", data=None):
        super().__init__(message=message, status_code=status.HTTP_404_NOT_FOUND, data=data)

class UnauthorizedException(AppException):
    def __init__(self, message: str = "Unauthorized", data=None):
        super().__init__(message=message, status_code=status.HTTP_401_UNAUTHORIZED, data=data)

class ForbiddenException(AppException):
    def __init__(self, message: str = "Forbidden", data=None):
        super().__init__(message=message, status_code=status.HTTP_403_FORBIDDEN, data=data)

class ConflictException(AppException):
    def __init__(self, message: str = "Conflict", data=None):
        super().__init__(message=message, status_code=status.HTTP_409_CONFLICT, data=data)

class BadRequestException(AppException):
    def __init__(self, message: str = "Bad request", data=None):
        super().__init__(message=message, status_code=status.HTTP_400_BAD_REQUEST, data=data)

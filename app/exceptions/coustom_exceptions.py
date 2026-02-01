from fastapi import HTTPException, status


# ==========================================================
#  GENERIC EXCEPTIONS (COMMON ACROSS MODULES)
# ==========================================================

class BadRequestException(HTTPException):
    def __init__(self, detail: str = "Invalid request."):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class UnauthorizedException(HTTPException):
    def __init__(self, detail: str = "Unauthorized access. Please log in."):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


class ForbiddenException(HTTPException):
    def __init__(self, detail: str = "You do not have permission to perform this action."):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class NotFoundException(HTTPException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} not found."
        )


class ConflictException(HTTPException):
    def __init__(self, detail: str = "Resource already exists."):
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)


class DatabaseException(HTTPException):
    def __init__(self, detail: str = "Database error occurred."):
        super().__init__(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail)


class InternalServerException(HTTPException):
    def __init__(self, detail: str = "Internal Server Error."):
        super().__init__(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail)


class ValidationException(HTTPException):
    def __init__(self, detail: str = "Request validation failed."):
        super().__init__(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=detail)


# ==========================================================
#  USER RELATED EXCEPTIONS
# ==========================================================

class UserAlreadyExistsException(ConflictException):
    def __init__(self, email: str):
        super().__init__(detail=f"User with email '{email}' already exists.")


class UserNotFoundException(NotFoundException):
    def __init__(self, identifier: str):
        super().__init__(resource=f"User '{identifier}'")


class InvalidCredentialsException(UnauthorizedException):
    def __init__(self):
        super().__init__(detail="Invalid email or password.")


class PasswordTooWeakException(ValidationException):
    def __init__(self):
        super().__init__(detail="Password does not meet strength requirements.")


class AccountDeactivatedException(ForbiddenException):
    def __init__(self):
        super().__init__(detail="This account is deactivated. Please contact support.")


class InvalidUserRoleException(ForbiddenException):
    def __init__(self, role: str):
        super().__init__(detail=f"Role '{role}' is not allowed for this operation.")


class EmailVerificationPendingException(ForbiddenException):
    def __init__(self):
        super().__init__(detail="Email verification pending. Please verify your email before logging in.")


# ==========================================================
#  MOVIE RELATED EXCEPTIONS
# ==========================================================

class MovieAlreadyExistsException(ConflictException):
    def __init__(self, title: str):
        super().__init__(detail=f"Movie '{title}' already exists in the database.")


class MovieNotFoundException(NotFoundException):
    def __init__(self, movie_id: int):
        super().__init__(resource=f"Movie ID {movie_id}")


class InvalidMovieDataException(ValidationException):
    def __init__(self):
        super().__init__(detail="Invalid movie data provided.")


class MoviePermissionDeniedException(ForbiddenException):
    def __init__(self):
        super().__init__(detail="You are not authorized to modify this movie.")


# ==========================================================
#  REVIEW RELATED EXCEPTIONS
# ==========================================================

class ReviewAlreadyExistsException(ConflictException):
    def __init__(self, user_id: int, movie_id: int):
        super().__init__(detail=f"User {user_id} has already reviewed movie {movie_id}.")


class ReviewNotFoundException(NotFoundException):
    def __init__(self, review_id: int):
        super().__init__(resource=f"Review ID {review_id}")


class InvalidRatingException(ValidationException):
    def __init__(self):
        super().__init__(detail="Rating value must be between 1 and 10.")


class ReviewPermissionDeniedException(ForbiddenException):
    def __init__(self):
        super().__init__(detail="You are not allowed to edit or delete this review.")


# ==========================================================
#  AUTHENTICATION & TOKEN RELATED EXCEPTIONS
# ==========================================================

class TokenMissingException(UnauthorizedException):
    def __init__(self):
        super().__init__(detail="Authorization token is missing in headers.")


class InvalidTokenException(UnauthorizedException):
    def __init__(self):
        super().__init__(detail="Invalid or expired JWT token.")


class TokenExpiredException(UnauthorizedException):
    def __init__(self):
        super().__init__(detail="Token has expired. Please log in again.")


class TokenRevokedException(UnauthorizedException):
    def __init__(self):
        super().__init__(detail="This token has been revoked or blacklisted.")


# ==========================================================
#  DATABASE & REPOSITORY LEVEL (3rd degree)
# ==========================================================

class RecordNotFoundInDBException(DatabaseException):
    def __init__(self, table: str, key: str):
        super().__init__(detail=f"No record found in table '{table}' for key '{key}'.")


class ForeignKeyConstraintException(DatabaseException):
    def __init__(self, table: str):
        super().__init__(detail=f"Foreign key constraint failed in table '{table}'.")


class UniqueConstraintViolationException(DatabaseException):
    def __init__(self, field: str):
        super().__init__(detail=f"Unique constraint violated for field '{field}'.")


class DatabaseConnectionException(DatabaseException):
    def __init__(self):
        super().__init__(detail="Failed to connect to the database.")


class TransactionFailedException(DatabaseException):
    def __init__(self):
        super().__init__(detail="Transaction failed or rolled back due to integrity error.")


# ==========================================================
#  SYSTEM LEVEL / SERVER EXCEPTIONS
# ==========================================================

class ExternalAPIException(HTTPException):
    def __init__(self, api_name: str):
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"External API '{api_name}' returned an error."
        )


class FileUploadException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File upload failed. Please check file format and size."
        )


class FileNotFoundException(HTTPException):
    def __init__(self, filename: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"File '{filename}' not found on server."
        )


class CacheConnectionException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to connect to cache (Redis)."
        )


class ConfigurationMissingException(HTTPException):
    def __init__(self, key: str):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Missing configuration key: {key}"
        )

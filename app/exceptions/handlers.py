from fastapi import Request, FastAPI
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from .coustom_exceptions import *  


def register_exception_handlers(app: FastAPI):
    """
    Registers global exception handlers for the application.
    """

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "error": exc.detail},
        )

    # Handle request validation errors (from Pydantic)
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "error": "Invalid input data.",
                "details": exc.errors(),
            },
        )

    # Handle database exceptions (custom)
    @app.exception_handler(DatabaseException)
    async def database_exception_handler(request: Request, exc: DatabaseException):
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(exc.detail)},
        )

    # Handle all custom Forbidden errors
    @app.exception_handler(ForbiddenException)
    async def forbidden_exception_handler(request: Request, exc: ForbiddenException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "error": exc.detail},
        )

    # Handle Unauthorized
    @app.exception_handler(UnauthorizedException)
    async def unauthorized_exception_handler(request: Request, exc: UnauthorizedException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "error": exc.detail},
        )

    # Handle Internal Server Exceptions
    @app.exception_handler(InternalServerException)
    async def internal_exception_handler(request: Request, exc: InternalServerException):
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": "Something went wrong on the server."},
        )

    # Generic fallback
    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": "Unexpected server error."},
        )

    return app

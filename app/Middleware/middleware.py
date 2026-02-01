from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from app.core.security import decode_access_token, get_token_from_header
from fastapi.responses import JSONResponse

class JWTMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip token verification for certain routes (e.g., login/register/docs)
        open_paths = [  "/auth/Login",
            "/auth/Register",
            "/auth/google/login",
            "/auth/callback",
            "/docs",
            "/openapi.json",
            "/redoc"]
        if any(request.url.path.startswith(path) for path in open_paths):
            return await call_next(request)

        try:
            # Extract and decode token
            token = get_token_from_header(request.headers.get("Authorization"))
            user = decode_access_token(token)

            # Attach user info to request context
            request.state.user = user

        except Exception as e:
            # Handle authentication errors gracefully
            return JSONResponse(
                {"detail": str(e.detail) if hasattr(e, "detail") else "Authentication failed"},
                status_code=401,
            )

        # Continue normal request flow
        response = await call_next(request)
        return response

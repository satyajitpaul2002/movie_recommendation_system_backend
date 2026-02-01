from fastapi import FastAPI
from app.api.v1.auth import app , auth
from app.api.v1.user import app , user
from app.api.v1.admin import app , admin
from app.Middleware.middleware import JWTMiddleware
from app.exceptions.handlers import register_exception_handlers

app = FastAPI(
    title="User Auth API",
    description="API for user registration, login and logout",
    version="1.0.0"
)
app.add_middleware(JWTMiddleware)
app.include_router(auth, prefix="/auth", tags=["Authorization"])
app.include_router(admin, prefix="/adminpanel", tags=["Admin Panel"])
app.include_router(user, prefix="/users", tags=["Users Panel"])
register_exception_handlers(app)
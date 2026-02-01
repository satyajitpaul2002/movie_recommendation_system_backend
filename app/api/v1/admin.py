from fastapi import FastAPI, Depends ,APIRouter ,HTTPException, Request, Query, Security
from sqlalchemy.orm import Session
from app.services.user import UserService
from app.services.movie import MovieService
from app.services.review import ReviewService
from app.schemas.user import  createUserByAdmin, UserResponse, UserUpdate
from app.schemas.movie import  MovieIN, MovieOUT
from app.db.session import get_db
from app.core.security import  admin_required
from fastapi.security import HTTPBearer
from app.core.logger import logger
from app.models.user import User
from typing import Optional
from app.core.logger import log_function

app  =  FastAPI()
admin =APIRouter(prefix="")
security  = HTTPBearer()

# ---------------- Admin Profile ----------------

@admin.get("/dashboard", dependencies=[Security(security)])
@log_function
@admin_required
async def admin_dashboard(request: Request):
    user = request.state.user
    return {"admin": user['username'], "role": user['role']}

# ---------------- Admin Added Movie----------------

@admin.post("/movie", response_model=MovieOUT,dependencies=[Security(security)])
@log_function
@admin_required
async def add_movie(request:Request,movie: MovieIN, db :Session = Depends(get_db)):
    user = request.state.user
    movie_add = MovieService(db)
    created_movie = movie_add.add_movie(movie, created_by=user["user_id"])
    return created_movie

# ---------------- Admin Deleted Movie----------------

@admin.delete('/movie/{movie_id}', dependencies=[Security(security)])
@log_function
@admin_required
async def delete_movie(request: Request,movie_id: int, db: Session = Depends(get_db)):
    user =request.state.user
    movie_del = MovieService(db)
    return movie_del.del_movie(movie_id)

# ---------------- Admin Deleted User----------------


@admin.delete('/user', dependencies=[Security(security)])
@log_function
@admin_required
async def delete_user(request: Request, id: int, db: Session = Depends(get_db)):
    user =request.state.user
    user_del = UserService(db)
    return user_del.soft_delete_user(id)


# ---------------- Admin added User----------------

@admin.post('/users', dependencies=[Security(security)])
@log_function
@admin_required
async def register_user(request: Request,user: createUserByAdmin, db: Session = Depends(get_db)):
    service = UserService(db)
    try:
        result = service.create_user(user)
        logger.info(f"User registered successfully: {user.username}")
        return result
    except Exception as e:
        logger.error(f"Failed to register user {user.username}: {e}")
        raise

# ---------------- Admin getting all User ---------------

@admin.get("/users", dependencies=[Security(security)])
@log_function
@admin_required
async def get_all_users(
    request: Request,
    db: Session = Depends(get_db),
    role: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort: Optional[str] = Query("created_at,desc"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100)
):
    """
    Fetch paginated users with filtering, searching, and sorting.
    """
    service = UserService(db)
    result = service.get_all_users(role, status, search, sort, page, size)

    # Convert ORM models to response schema
    return {
        "total": result["total"],
        "page": result["page"],
        "size": result["size"],
        "users": [UserResponse.from_orm(u) for u in result["users"]]
    }

# ---------------- Admin getting User by Id----------------

@admin.get('/users/{id}', dependencies=[Security(security)], response_model=UserResponse)
@log_function
@admin_required
async def get_user_by_id(request: Request, id: int, db: Session= Depends(get_db)):
    user = db.query(User).filter(User.id==id).first()
    if not user:
        return HTTPException (status_code=404, detail = "User not found")
    return user

# ---------------- Admin getting User by Id----------------

@admin.delete('/reviews/{id}', dependencies=[Security(security)])
@log_function
@admin_required
async def delete_review(request: Request, id: int, db: Session = Depends(get_db)):
    review = ReviewService(db)
    return review.del_review(id)


# ---------------- Admin Approves a Movie ----------------
@admin.put("/movies/{id}/approve", dependencies=[Security(security)])
@log_function
@admin_required
async def approve_movie_by_admin(request: Request, id: int, db: Session = Depends(get_db)):
    approve = MovieService(db)
    return approve.approve_movie(id)

# ---------------- Admin Changes user details ----------------

@admin.put("/users/{id}", dependencies=[Security(security)])
@log_function
@admin_required
async def update_user(request: Request, id: int, update_data: UserUpdate, db: Session = Depends(get_db)):
    service = UserService(db)
    admin_user = request.state.user  # comes from JWTMiddleware or similar
    updated_user = service.modify_Users(id, update_data, admin_user)
    return {"message": "User updated successfully", "user": updated_user}

# @admin.get("/getallmovie{id}", dependencies=[Security(security)])
# @admin_required
# async def all_user(request:Request, id:int, db: Session = Depends(get_db)):
#     get_all = ReviewService(db)
#     return get_all.get_all_movie_by_id(id)


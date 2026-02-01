from fastapi import FastAPI, Depends ,APIRouter ,Request, Security
from sqlalchemy.orm import Session
from app.services.movie import MovieService
from app.services.review import ReviewService
from app.schemas.review import  ReviewIN
from app.db.session import get_db
from app.core.security import login_required
from fastapi.security import  HTTPBearer
from app.core.logger import log_function

app  =  FastAPI()
user =APIRouter(prefix="")
security = HTTPBearer()

# ---------------- Profile ----------------

@user.get("/profile", dependencies=[Security(security)])
@log_function
@login_required
async def profile(request: Request):
    user = request.state.user
    return {"message": f"Welcome {user['username']}", "role": user['role']}


# ---------------- everyone See Movie----------------

@user.get("/get_movie", dependencies=[Security(security)])
@log_function
@login_required
async def get_movie(request:Request,db: Session = Depends(get_db)):
    user = request.state.user
    movie_show = MovieService(db)
    movies = movie_show.show_movie()
    return [
    {
        "id": m.id,
        "title": m.title,
        "description": m.description,
        "genre": m.genre,
        "language": m.language,
        "director": m.director,
        "created_by": m.created_by,
    }
    for m in movies
]

# -------------- user posting Reviews ------------------

@user.post("/post_review", dependencies=[Security(security)])
@log_function
@login_required
async def post_review(request: Request,review: ReviewIN, db: Session = Depends(get_db)):
    user = request.state.user
    review_service = ReviewService(db)
    give_review = review_service.add_review(review, review_by=user["user_id"])
    return give_review
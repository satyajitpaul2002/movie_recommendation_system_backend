from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories.movie_repository import MovieRepository
from app.schemas.movie import MovieIN, MovieOUT
class MovieService:
    def __init__(self, db: Session):
        self.repo = MovieRepository(db)

    def add_movie(self, movie: MovieIN, created_by: int):
        result =  self.repo.create_movie(movie, created_by)
        

    def show_movie(self):
        movies = self.repo.get_all_movies()
        if not movies:
            raise HTTPException(status_code=404, detail="No movies found")
        return movies

    def del_movie(self, movie_id: int):
        deleted = self.repo.delete_movie(movie_id)
        return {"message": f"Movie '{deleted.title}' deleted successfully", "id": deleted.id}

    def approve_movie(self, id: int):
        approved = self.repo.approve_movie(id)
        return {"message": f"Movie '{approved.id}' Approved", "id": approved.id}
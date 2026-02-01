from fastapi import HTTPException
from sqlalchemy.orm import Session
import app.models as models
from app.schemas.movie import MovieIN, MovieOUT


class MovieRepository:

    """"Creting a movie and return the new movie"""

    def __init__(self, db: Session):
        self.db = db

    def create_movie(self, movie: MovieIN, created_by: int):
        new_movie = models.Movies(
            title=movie.title,
            description=movie.description,
            genre=movie.genre,
            language=movie.language,
            director=movie.director,
            created_by=created_by
        )
        self.db.add(new_movie)
        self.db.commit()
        self.db.refresh(new_movie)
        return new_movie

    def get_all_movies(self):

        """This function is used for the getting all movies together."""
        
        return self.db.query(models.Movies).all()

    def get_movie_by_id(self, movie_id: int):

        "This function is used for fetching movie by id"

        return self.db.query(models.Movies).filter(models.Movies.id == movie_id).first()

    def delete_movie(self, movie_id: int):

        """This function is deleting the movie """

        movie = self.get_movie_by_id(movie_id)
        if not movie:
            raise HTTPException(status_code=404, detail=f"Movie with ID {movie_id} not found")
        self.db.delete(movie)
        self.db.commit()
        return movie

    def approve_movie(self, movie_id: int):

        """If any admin add any movie then some admin can also approve the movie by this
        function so that users can see that movies in watchlist"""
        
        movie = self.get_movie_by_id(movie_id)
        if not movie:
            raise HTTPException(status_code=404, detail=f"Movie with ID {movie_id} not found")
        movie.approved = True
        self.db.commit()
        self.db.refresh(movie)
        return movie

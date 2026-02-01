from sqlalchemy.orm import Session
from fastapi import HTTPException
import app.models as models

class ReviewRepository:
    def __init__(self, db: Session):
        self.db = db

    # ----------------- ADD REVIEW -----------------
    def add_review(self, movie_id: int, rating: float, comment: str, user_id: int):
        """Insert new review and return it."""
        new_review = models.Reviews(
            movie_id=movie_id,
            rating=rating,
            comment=comment,
            user_id=user_id
        )
        self.db.add(new_review)
        self.db.commit()
        self.db.refresh(new_review)
        return new_review

    # ----------------- DELETE REVIEW -----------------
    def delete_review(self, id: int):
        """Delete a review by ID and return its movie_id."""
        deleted_review = self.db.query(models.Reviews).filter(models.Reviews.id == id).first()
        if not deleted_review:
            return None

        movie_id = deleted_review.movie_id
        self.db.delete(deleted_review)
        self.db.commit()
        return movie_id

    # ----------------- GET MOVIE -----------------
    def get_movie(self, movie_id: int):
        """Return movie object by ID."""
        return self.db.query(models.Movies).filter(models.Movies.id == movie_id).first()

    # ----------------- GET RATINGS -----------------
    def get_movie_ratings(self, movie_id: int):
        """Return list of ratings for a movie."""
        all_ratings = (
            self.db.query(models.Reviews.rating)
            .filter(models.Reviews.movie_id == movie_id)
            .all()
        )
        return [r[0] for r in all_ratings] if all_ratings else []

    # ----------------- UPDATE MOVIE RATING -----------------
    def update_movie_rating(self, movie_id: int, new_rating: float):
        """Update average rating in movie table."""
        movie = self.get_movie(movie_id)
        if not movie:
            return None

        movie.rating = new_rating
        self.db.commit()
        self.db.refresh(movie)
        return movie
    
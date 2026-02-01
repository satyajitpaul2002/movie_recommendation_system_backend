from fastapi import HTTPException
from app.repositories.review_repository import ReviewRepository
import app.models as models

class ReviewService:
    def __init__(self, db):
        self.repo = ReviewRepository(db)
        self.db = db

    def add_review(self, review, review_by: int):
        """Business logic for adding review + updating rating."""
        new_review = self.repo.add_review(
            movie_id=review.movie_id,
            rating=review.rating,
            comment=review.comment,
            user_id=review_by
        )

        # Update movie's average rating
        ratings_list = self.repo.get_movie_ratings(review.movie_id)
        if ratings_list:
            new_avg = sum(ratings_list) / len(ratings_list)
            self.repo.update_movie_rating(review.movie_id, new_avg)

        return new_review

    def del_review(self, id: int):
        """Delete review + recalculate movie rating."""
        movie_id = self.repo.delete_review(id)
        if not movie_id:
            raise HTTPException(
                status_code=404,
                detail=f"Review with id {id} not found"
            )

        # Recalculate rating after deletion
        ratings_list = self.repo.get_movie_ratings(movie_id)
        new_avg = sum(ratings_list) / len(ratings_list) if ratings_list else 0
        self.repo.update_movie_rating(movie_id, new_avg)

        return {"message": f"Review with id {id} deleted successfully"}
    
    # def get_all_detailed_reviw(self):
    #     result = self.db.query(models.User.id,models.User.username, models.Reviews.comment, models.Movies.title).join(models.Reviews, models.User.id == models.Reviews.user_id).join(models.Movies,models.Reviews.movie_id==models.Movies.id ).all()
    #     return [
    #     {
    #         "user_id": r.id,
    #         "username": r.username,
    #         "comment": r.comment,
    #         "movie": r.title
    #     }
    #     for r in result
    # ]
    # def get_all_movie_by_id(self, id: int):
    #     result = self.db.query(models.User.id, models.Movies.title).join(models.Movies, models.Movies.created_by==models.User.id).filter(models.User.id==id).all()

    #     return [
    #     {
    #         "user_id": r.id,
    #         "movie": r.title
    #     }
    #     for r in result
    # ]

    

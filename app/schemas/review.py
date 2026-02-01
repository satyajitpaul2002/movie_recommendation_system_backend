from pydantic import BaseModel, Field
from typing import Optional

class ReviewIN(BaseModel):
    movie_id: int
    rating: float
    comment: Optional[str] = None
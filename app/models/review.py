from sqlalchemy import Column, Integer, BigInteger, String, Text, Float, Boolean, Enum, TIMESTAMP, Date, ForeignKey, text

from sqlalchemy.orm import relationship

from app.db.base import Base

# ----------------- Reviews -----------------

class Reviews(Base):

    __tablename__ = "Reviews"

    id = Column(Integer, primary_key=True)

    movie_id = Column(Integer, ForeignKey("Movies.id", ondelete="CASCADE"), nullable=False)

    user_id = Column(Integer, ForeignKey("User.id", ondelete="CASCADE"), nullable=False)

    rating = Column(Float)

    comment = Column(Text)

    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    updated_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'), onupdate=text('CURRENT_TIMESTAMP'))

    movie = relationship("Movies", back_populates="reviews")

    user = relationship("User", back_populates="reviews")
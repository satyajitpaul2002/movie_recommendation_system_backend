from sqlalchemy import Column, Integer, BigInteger, String, Text, Float, Boolean, Enum, TIMESTAMP, Date, ForeignKey, text

from sqlalchemy.orm import relationship

from app.db.base import Base
# ----------------- Movies -----------------

class Movies(Base):

    __tablename__ = "Movies"

    id = Column(Integer, primary_key=True)

    title = Column(String(255), nullable=False)

    description = Column(Text)

    genre = Column(String(100))

    language = Column(String(50))

    director = Column(String(100))

    cast = Column(Text)

    release_year = Column(Integer)

    poster_url = Column(Text)

    rating = Column(Float, default=0.0)

    approved = Column(Boolean, default=False)

    created_by = Column(Integer, ForeignKey("User.id", ondelete="CASCADE"), nullable=False)

    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    updated_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'), onupdate=text('CURRENT_TIMESTAMP'))

    creator = relationship("User", back_populates="movies_created")

    reviews = relationship("Reviews", back_populates="movie", cascade="all, delete-orphan",
    passive_deletes=True)

    watchlist = relationship("Watchlist", back_populates="movie")

    availability = relationship("Movie_Availability", back_populates="movie")

    recommendations = relationship("Recommendation", back_populates="recommended_movie")

    # ----------------- Watchlist -----------------

class Watchlist(Base):

    __tablename__ = "Watchlist"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("User.id", ondelete="CASCADE"), nullable=False)

    movie_id = Column(Integer, ForeignKey("Movies.id", ondelete="CASCADE"), nullable=False)

    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    user = relationship("User", back_populates="watchlist")

    movie = relationship("Movies", back_populates="watchlist")

    # ----------------- Platforms -----------------

class Platforms(Base):

    __tablename__ = "Platforms"

    id = Column(Integer, primary_key=True)

    name = Column(String(100), nullable=False)

    type = Column(String(50))  # Could use Enum, but keeping as string

    website = Column(Text)

    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    availability = relationship("Movie_Availability", back_populates="platform")

# ----------------- Regions -----------------

class Regions(Base):

    __tablename__ = "Regions"

    id = Column(Integer, primary_key=True)

    name = Column(String(100), nullable=False)

    code = Column(String(50), unique=True)

    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    availability = relationship("Movie_Availability", back_populates="region")

# ----------------- Movie_Availability -----------------

class Movie_Availability(Base):

    __tablename__ = "Movie_Availability"

    id = Column(Integer, primary_key=True)

    movie_id = Column(Integer, ForeignKey("Movies.id", ondelete="CASCADE"), nullable=False)

    platform_id = Column(BigInteger, ForeignKey("Platforms.id", ondelete="CASCADE"), nullable=False)

    region_id = Column(BigInteger, ForeignKey("Regions.id", ondelete="CASCADE"), nullable=False)

    availability_type = Column(String(50))  # Could be Enum

    start_date = Column(Date)

    end_date = Column(Date)

    url = Column(Text)

    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    updated_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'), onupdate=text('CURRENT_TIMESTAMP'))

    movie = relationship("Movies", back_populates="availability")

    platform = relationship("Platforms", back_populates="availability")

    region = relationship("Regions", back_populates="availability")

    # ----------------- ecommendation -----------------

class Recommendation(Base):

    __tablename__ = "Recommendation"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("User.id", ondelete="CASCADE"), nullable=False)

    recommended_movie_id = Column(Integer, ForeignKey("Movies.id", ondelete="CASCADE"), nullable=False)

    reason = Column(Text)

    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    user = relationship("User", back_populates="recommendations")

    recommended_movie = relationship("Movies", back_populates="recommendations")


 


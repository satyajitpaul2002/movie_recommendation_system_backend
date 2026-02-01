
from sqlalchemy import Column, Integer, BigInteger, String, Text, Float, Boolean, Enum, TIMESTAMP, Date, ForeignKey, text

from sqlalchemy.orm import relationship

from app.db.base import Base

# ----------------- User -----------------

class User(Base):

    __tablename__ = "User"

    id = Column(Integer, primary_key=True, index=True)

    username = Column(String(100), unique=True, nullable=False)

    email = Column(String(255), unique=True, nullable=False)

    password = Column(String(255), nullable= False)

    role = Column(Enum('admin', 'user'), server_default='user')

    status = Column(Enum('active', 'suspended'), server_default='active')

    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    updated_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'), onupdate=text('CURRENT_TIMESTAMP'))

    logins = relationship("User_Logins",back_populates="user",cascade="all, delete-orphan",passive_deletes=True)

    movies_created = relationship("Movies", back_populates="creator")

    reviews = relationship("Reviews", back_populates="user")

    watchlist = relationship("Watchlist", back_populates="user")

    activities = relationship("User_Activity_Logs", back_populates="user")
    recommendations = relationship("Recommendation", back_populates="user")

# ----------------- User_Logins -----------------

class User_Logins(Base):

    __tablename__ = "User_Logins"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("User.id", ondelete="CASCADE"), nullable=False)

    token = Column(String(255), unique=True, nullable=False)

    status = Column(Enum('active', 'suspended'), server_default='active')

    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    expiration_date = Column(TIMESTAMP)

    user = relationship("User", back_populates="logins")



# ----------------- User_Activity_Logs -----------------

class User_Activity_Logs(Base):

    __tablename__ = "User_Activity_Logs"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("User.id", ondelete="CASCADE"), nullable=False)

    action_type = Column(String(100))

    description = Column(Text)

    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    user = relationship("User", back_populates="activities")


from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class RoleEnum(str, Enum):
    admin = "admin"
    user = "user"

class StatusEnum(str, Enum):
    active = "active"
    suspended = "suspended"

class createUser(BaseModel):
    username: str
    email: str
    password: str
    

class createUserByAdmin(BaseModel):
    username: str
    email: str
    password: str
    role: str = "user"

class UserResponse(BaseModel):
    username: str
    status: str
    role: str
    email: str

    model_config = {"from_attributes": True}

class UserOUT(BaseModel):
    id: int

class UserUpdate(BaseModel):
    """Schema for updating user details by admin."""
    
    role: Optional[RoleEnum] = Field(None, description="Role can be admin, user, moderator, etc.")
    status: Optional[StatusEnum] = Field(None, description="User account status, e.g., active/inactive/suspended")

    class Config:
        from_attributes = True

class SetPassword(BaseModel):
    email: str
    password: str

class LoginUser(BaseModel):
    email: str
    password: str



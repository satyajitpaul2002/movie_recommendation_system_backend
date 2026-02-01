from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.utils.validators import is_strong_password
from app.core.security import hash_password, verify_password, create_access_token
from app.repositories.user_repository import UserRepository
from app.core.logger import logger
from app.models import User

class ValidateUser:
    def __init__(self, db: Session):
        self.repo = UserRepository(db)
    def login_verify(self, user):
        db_user = self.repo.get_user_by_email(user.email)
        if not db_user:
            raise HTTPException(status_code=400, detail="user does not exists")
        password_verification  = verify_password(user.password , db_user.password)

        if not password_verification:
            raise HTTPException(status_code=400, detail="user verification failed")
        acess_token, expire =  create_access_token(db_user.id , db_user.username, db_user.role)

        login_data = self.repo.create_login_token(db_user.id, acess_token, expire)

        return { "access_token": acess_token, "token_type": "bearer" }
    
    def logout(self, user: dict):
        """
        Logs out all active sessions for the given user.
        """
        user_id = user.get("user_id")
        username = user.get("username")

        logger.info(f"Logout initiated for user_id={user_id}, username={username}")

        try:
            suspended_count = self.repo.suspend_all_active_sessions(user_id)

            if suspended_count == 0:
                raise HTTPException(status_code=404, detail="No active sessions found for this user")

            return {
                "message": f"All {suspended_count} active sessions for user {username} (ID={user_id}) have been logged out successfully."
            }

        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"Unexpected error during logout for user_id={user_id}: {e}")
            raise HTTPException(status_code=500, detail="Unexpected error during logout")


class UserService:
    def __init__(self, db: Session):
        self.repo = UserRepository(db)

    def create_user(self, user):
        # Check if email already exists
        existing_user = self.repo.get_user_by_email(user.email)
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already exists")

        # Validate password strength
        if not is_strong_password(user.password):
            raise HTTPException(
                status_code=400,
                detail="Password too weak. Must be 8+ chars, include uppercase, lowercase, number & special char."
            )

        # Hash password
        
        hashed_pw = hash_password(user.password)
        role = getattr(user, "role", "user") or "user"
        # Create new user record
        new_user = self.repo.create_user(user.username, user.email, role, hashed_pw)
        # Return response
        return {
            "id": new_user.id,
            "username": new_user.username,
            "email": new_user.email,
            "role": new_user.role,
            "created_at": new_user.created_at
        }
    
    
    def soft_delete_user(self, id: int):
        """Suspend user using repository logic and return response."""
        deleted_user = self.repo.suspend_user(id)
        if not deleted_user:
            raise HTTPException(status_code=404, detail=f"User with ID {id} not found")

        return {
            "message": f"User '{id}' suspended successfully",
            "id": id
        }
    
    def get_all_users(
        self,
        role=None,
        status=None,
        search=None,
        sort="created_at,desc",
        page=1,
        size=10
    ):
        sort_field, sort_order = sort.split(",")
        data, error = self.repo.get_all_users(
            role, status, search, sort_field, sort_order, page, size
        )
        if error:
            raise HTTPException(status_code=400, detail=error)
        return data
    
    def modify_Users(self, id: int, update_data, admin_user: dict):
        update_dict = update_data.model_dump(exclude_unset=True)
        if not update_dict:
            raise HTTPException(status_code=400, detail="No update data provided")

        result, error = self.repo.update_user(id, update_dict)
        if error:
            if error == "User not found":
                raise HTTPException(status_code=404, detail=error)
            raise HTTPException(status_code=400, detail=error)

        user = result["user"]
        changes = result["changes"]

        # Call repo method for logging
        description = f"Updated User ID {id}: {', '.join(changes)}"
        self.repo.log_admin_action(
            admin_user_id=admin_user["user_id"],
            action_type="User Update",
            description=description
        )

        return user
    


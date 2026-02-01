from sqlalchemy.orm import Session
from fastapi import HTTPException 
import app.models as models
from app.core.security import decode_access_token
from datetime import datetime
from app.core.logger import logger
from typing import Optional

class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    # ----------------- User CRUD -----------------
    def get_user_by_email(self, email: str):
        return self.db.query(models.User).filter(models.User.email == email).first()

    def create_user(self, username: str, email: str,  role: str="user", password: str =""):
        new_user = models.User(
            username=username,
            email=email,
            password=password,
            role=role
        )
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)
        return new_user

    # ----------------- User Login -----------------
    def create_login_token(self, user_id: int, token: str, expiration_date):
        login_data = models.User_Logins(
            user_id=user_id,
            token=token,
            expiration_date=expiration_date
        )
        self.db.add(login_data)
        self.db.commit()
        self.db.refresh(login_data)
        return login_data

    def get_active_login_by_token(self, token: str):
        logger.debug(f"Fetching active login record for token prefix={token[:10]}...")
    # Fetch the active login record
        login_record = (
            self.db.query(models.User_Logins)
            .filter(
                models.User_Logins.token == token,
                models.User_Logins.status == "active"
            )
            .first()
        )

        if not login_record:
            logger.warning(f"No active login record found for token prefix={token[:10]}")
            return None

        try:
            payload = decode_access_token(token)
            logger.debug(f"Decoded payload for token prefix={token[:10]} => {payload}")
            exp_timestamp = payload.get("exp")

            if not isinstance(exp_timestamp, (int, float)):
                logger.warning(f"Invalid exp format for token prefix={token[:10]} — suspending token.")
                login_record.status = "suspended"
                self.db.commit()
                return None

            exp_datetime = datetime.fromtimestamp(float(exp_timestamp))

            if datetime.utcnow() > exp_datetime:
                logger.info(f"Token prefix={token[:10]} expired at {exp_datetime}, marking as suspended.")
                login_record.status = "suspended"
                self.db.commit()
                return None

        except Exception as e:
            logger.exception(f"Token decoding failed for prefix={token[:10]} — suspending token. Error: {e}")
            login_record.status = "suspended"
            self.db.commit()
            return None
        
        logger.debug(f"Active login record found for user_id={login_record.user_id}")
        return login_record

    def suspend_token(self, token: str):
        login_record = self.get_active_login_by_token(token)
        if not login_record:
            raise HTTPException(status_code=401, detail="Token invalid or already logged out")
        login_record.status = "suspended"
        self.db.commit()
        return login_record
    
    def suspend_any_token(self, login_record):
        """
        Suspend a given login record directly, bypassing get_active_login_by_token().
        Optionally commit after update.
        """
        
        if login_record.status != "active":
            # Already suspended or expired, just skip
            logger.debug(f"Token for user_id={login_record.user_id} already {login_record.status}, skipping suspend.")
            return

        login_record.status = "suspended"
        login_record.logged_out_at = datetime.utcnow()
        logger.info(f"Suspended token prefix={login_record.token[:10]} for user_id={login_record.user_id}")

    def get_all_active_user(self,user_id: int):
            return self.db.query(models.User_Logins).filter(models.User_Logins.user_id == user_id,models.User_Logins.status == "active").all()
    
    def suspend_all_active_sessions(self, user_id: int):
        """
        Suspend all active sessions for a given user.
        Uses get_all_active_user() and suspend_any_token().
        """
        try:
            active_sessions = self.get_all_active_user(user_id)
            if not active_sessions:
                logger.warning(f"No active sessions found for user_id={user_id}")
                return 0

            suspended_count = 0
            for record in active_sessions:
                self.suspend_any_token(record)
                suspended_count += 1

            self.db.commit()
            logger.info(f"Suspended {suspended_count}/{len(active_sessions)} sessions for user_id={user_id}")
            return suspended_count

        except Exception as e:
            logger.exception(f"Failed to suspend sessions for user_id={user_id}: {e}")
            self.db.rollback()
            raise HTTPException(status_code=500, detail="Database error during session suspension")
            
    def get_all_users(
        self,
        role: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
        sort_field: str = "created_at",
        sort_order: str = "desc",
        page: int = 1,
        size: int = 10,
    ):
        query = self.db.query(models.User)

        # Filtering
        if role:
            query = query.filter(models.User.role == role)
        if status:
            query = query.filter(models.User.status == status)

        # Searching
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                (models.User.username.ilike(search_pattern)) | 
                (models.User.email.ilike(search_pattern))
            )

        # Sorting
        sort_column = getattr(models.User, sort_field, None)
        if sort_column is None:
            return None, "Invalid sort field"

        if sort_order.lower() == "desc":
            sort_column = sort_column.desc()

        query = query.order_by(sort_column)

        # Pagination
        total = query.count()
        users = query.offset((page - 1) * size).limit(size).all()

        return {"total": total, "page": page, "size": size, "users": users}, None
    
    def suspend_user(self, user_id: int):
        """
        Soft-delete (suspend) a user account and all their active sessions.
        """
        # Fetch the user
        user = self.db.query(models.User).filter(models.User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User with ID {user_id} not found")

        # Mark the user as suspended (soft delete)
        user.status = "suspended"
        self.db.commit()
        self.db.refresh(user)

        # Suspend all active sessions for that user
        try:
            self.suspend_all_active_sessions(user_id)
        except Exception as e:
            logger.warning(f"Failed to suspend active sessions for user_id={user_id}: {e}")

        logger.info(f"User ID {user_id} suspended successfully")
        return user

    def update_user(self, id: int, update_dict: dict):
        user = self.db.query(models.User).filter(models.User.id == id).first()
        if not user:
            return None, "User not found"

        changes = []
        for key, value in update_dict.items():
            if hasattr(user, key):
                old_value = getattr(user, key)
                if old_value != value:
                    setattr(user, key, value)
                    changes.append(f"{key}: {old_value} → {value}")

        if not changes:
            return None, "No changes detected"

        # Commit user changes
        self.db.commit()
        self.db.refresh(user)

        return {"user": user, "changes": changes}, None
    
    def log_admin_action(self, admin_user_id: int, action_type: str, description: str):
        """Insert a record in User_Activity_Logs table."""
        activity_log = models.User_Activity_Logs(
            user_id=admin_user_id,
            action_type=action_type,
            description=description
        )
        self.db.add(activity_log)
        self.db.commit()
        return activity_log




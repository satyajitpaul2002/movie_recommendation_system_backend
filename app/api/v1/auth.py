from fastapi import FastAPI, Depends ,APIRouter ,HTTPException, Request,  Security
from sqlalchemy.orm import Session
from app.services.user import UserService, ValidateUser
from app.schemas.user import createUser , LoginUser
from app.db.session import get_db
from fastapi.security import HTTPBearer
from app.core.logger import log_function

app  =  FastAPI()
auth =APIRouter(prefix="")


# ---------------- Registration ----------------
@auth.post('/Register')
@log_function
def register_user(user: createUser, db: Session = Depends(get_db)):
    service = UserService(db)
    result = service.create_user(user)
    return result

# ---------------- Login ----------------
@auth.post('/Login')
@log_function
def user_verification(user: LoginUser, db: Session = Depends(get_db)):
    verify = ValidateUser(db)
    result = verify.login_verify(user)
    return result

# ---------------- Logout ----------------
security = HTTPBearer()

@auth.post('/Logout', dependencies=[Security(security)])
@log_function
def logout_users(request: Request, db: Session = Depends(get_db)):
    user = getattr(request.state, "user", None)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    logout = ValidateUser(db)
    result = logout.logout(user)
    return result




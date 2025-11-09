from fastapi import APIRouter , status
from schemas import SingUpModel
from database import  session , engine
from models import User
from fastapi.exceptions import HTTPException
from werkzeug.security import generate_password_hash, check_password_hash
auth_router = APIRouter(
    prefix="/auth",
)

session = session(bind=engine)

@auth_router.get("/")
async def welcome():
    return {"message": "AUTH ROUTE"}

@auth_router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(user: SingUpModel):
    db_email = session.query(User).filter(User.email == user.email).first()
    if db_email is not None:
        raise HTTPException(  # ← raise qo'shing!
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    db_username = session.query(User).filter(User.username == user.username).first()
    if db_username is not None:
        raise HTTPException(  # ← raise qo'shing!
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    new_user = User(
        username=user.username,  # ← name emas, username
        email=user.email,
        password=generate_password_hash(user.password),
        is_active=user.is_active,
        is_staff=user.is_staff,
    )

    session.add(new_user)
    session.commit()
    data = {
        'id':new_user.id,
        'username':new_user.username,
        'email':new_user.email,
        'is_active':new_user.is_active,
        'is_staff':new_user.is_staff,
    }
    response_model = {
        "success": True,
        "code": status.HTTP_201_CREATED,
        "message": "User created successfully",
        "data": data
    }
    return response_model
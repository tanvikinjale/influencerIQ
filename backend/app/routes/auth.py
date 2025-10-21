# from fastapi import APIRouter, HTTPException, Depends
# from fastapi.security import OAuth2PasswordRequestForm
# from app.utils.jwt_utils import create_access_token
# from app.database import get_db
# from app.models.task import UserRegister

# router = APIRouter()

# @router.post("/register")
# async def register(user: UserRegister):
#     db = get_db()
#     existing_user = db.users.find_one({"email": user.email})
#     if existing_user:
#         raise HTTPException(status_code=400, detail="Email already exists")
    
#     db.users.insert_one({
#         "username": user.username,
#         "email": user.email,
#         "password": user.password  # Hash password in production
#     })
#     return {"message": "User registered successfully"}

# @router.post("/login")
# async def login(user: UserRegister):
#     db = get_db()
#     user1 = db.users.find_one({"email": user.email, "password": user.password}) # type: ignore
#     if not user1:
#         raise HTTPException(status_code=401, detail="Invalid credentials")
#     token = create_access_token(data={"user_id": str(user1["_id"])}) 
#     return {"userId": str(user1["_id"]),"access_token": token, "token_type": "bearer"}
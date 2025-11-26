from fastapi import APIRouter, HTTPException, Request
from models.user import UserCreate, UserResponse, User
import hashlib

router = APIRouter()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

@router.post("/register")
async def register(user_data: UserCreate, request: Request):
    db = request.app.state.db
    
    # Check if user exists
    existing_user = await db.users.find_one({"username": user_data.username})
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Create new user
    user = User(
        username=user_data.username,
        password=hash_password(user_data.password)
    )
    
    await db.users.insert_one(user.dict())
    
    return {"success": True, "message": "User registered successfully"}

@router.post("/login")
async def login(user_data: UserCreate, request: Request):
    db = request.app.state.db
    
    # Find user
    user = await db.users.find_one({
        "username": user_data.username,
        "password": hash_password(user_data.password)
    })
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    return {"success": True, "message": "Login successful", "username": user["username"]}
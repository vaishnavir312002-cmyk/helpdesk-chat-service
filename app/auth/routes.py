from fastapi import APIRouter, Depends, Header
from backend.chat_service.app.auth.models import UserCreate, UserLogin, PasswordChange
from backend.chat_service.app.auth.utils import (
    hash_password,
    verify_password,
    create_token,
    decode_token,
)
from backend.mongodb_service.app.mongodb.mongodb_client import users_collection

from bson import ObjectId

auth_router = APIRouter(prefix="/auth")


# ---------------- REGISTER ----------------
@auth_router.post("/register")
async def register_user(data: UserCreate):
    """
    Register a normal user. Password is hashed and role is set to 'user'.
    """
    existing = await users_collection.find_one({"email": data.email})
    if existing:
        return {"error": "User already exists"}

    user_doc = {
        "name": data.name,
        "email": data.email,
        "mobile": data.mobile,
        "role": "user",
        "password": hash_password(data.password),
    }

    await users_collection.insert_one(user_doc)
    return {"message": "User registered successfully"}


# ---------------- LOGIN ----------------
@auth_router.post("/login")
async def login_user(data: UserLogin):
    """
    Login endpoint used by the Streamlit frontend.

    It returns a JSON object containing:
    - token
    - role
    - email
    - name
    - mobile

    If the user does not exist and is using the well-known admin email,
    an admin account is bootstrapped automatically.
    """
    # Try to find existing user
    user = await users_collection.find_one({"email": data.email})

    # Auto-bootstrap admin if not present
    if not user and data.email == "admin@gmail.com":
        admin_doc = {
            "name": "Administrator",
            "email": data.email,
            "mobile": None,
            "role": "admin",
            "password": hash_password(data.password),
        }
        await users_collection.insert_one(admin_doc)
        user = admin_doc

    # Still not found?
    if not user:
        return {"error": "Invalid credentials"}

    # Password check
    if not verify_password(data.password, user.get("password", "")):
        return {"error": "Invalid credentials"}

    # Build token payload
    token_payload = {
        "user_id": str(user.get("_id")) if "_id" in user else None,
        "role": user.get("role", "user"),
    }
    token = create_token(token_payload)

    return {
        "token": token,
        "role": user.get("role", "user"),
        "email": user.get("email"),
        "name": user.get("name"),
        "mobile": user.get("mobile"),
    }


# ---------------- CURRENT USER ----------------
async def get_current_user(Authorization: str = Header(default=None)):
    if not Authorization:
        return None

    token = Authorization.replace("Bearer ", "")
    data = decode_token(token)
    return data


@auth_router.get("/me")
async def me(user=Depends(get_current_user)):
    if not user:
        return {"error": "Invalid token"}
    return user


# ---------------- CHANGE PASSWORD ----------------
@auth_router.post("/change-password")
async def change_password(data: PasswordChange, user=Depends(get_current_user)):
    if not user:
        return {"error": "Invalid or missing token"}

    db_user = await users_collection.find_one({"_id": ObjectId(user["user_id"])})

    if not verify_password(data.old_password, db_user["password"]):
        return {"error": "Old password is incorrect"}

    new_hashed = hash_password(data.new_password)
    await users_collection.update_one(
        {"_id": ObjectId(user["user_id"])},
        {"$set": {"password": new_hashed}},
    )

    return {"message": "Password updated successfully"}

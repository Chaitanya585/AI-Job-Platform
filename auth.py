from passlib.context import CryptContext
from jose import jwt

SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

import bcrypt

def hash_password(password: str):

    password = password[:72]   # bcrypt limit fix

    salt = bcrypt.gensalt()

    return bcrypt.hashpw(password.encode("utf-8"), salt)

def verify_password(password: str, hashed_password: bytes):

    password = password[:72]

    return bcrypt.checkpw(password.encode("utf-8"), hashed_password)

def create_token(data: dict):
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)
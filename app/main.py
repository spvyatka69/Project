
from fastapi import FastAPI, Request, Form, HTTPException, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
# from jose import JWTError, jwt
# from passlib.context import CryptContext
import aiomysql
import asyncio
from datetime import datetime, timedelta
import os
from typing import Optional

# Конфигурация JWT
SECRET_KEY = "your-secret-key"  # Замените на свой секретный ключ
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Конфигурация базы данных
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'your_username',
    'password': 'your_password',
    'db': 'your_database',
}

app = FastAPI()

# Настройка шаблонов
templates = Jinja2Templates(directory="templates")
 
# Настройка хеширования паролей
# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Функция для проверки пароля
# def verify_password(plain_password, hashed_password):
#     return pwd_context.verify(plain_password, hashed_password)
 
# Функция для хеширования пароля
# def get_password_hash(password):
#     return pwd_context.hash(password)

# Функция для создания JWT токена
# def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
#     to_encode = data.copy()
#     if expires_delta:
#         expire = datetime.utcnow() + expires_delta
#     else:
#         expire = datetime.utcnow() + timedelta(minutes=15)
#     to_encode.update({"exp": expire})
#     encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
#     return encoded_jwt
# 
# Подключение к базе данных
async def get_db():
    conn = await aiomysql.connect(**DB_CONFIG)
    return conn

# Получить пользователя по логину
async def get_user(login: str):
    conn = await get_db()
    async with conn.cursor() as cursor:
        await cursor.execute("SELECT login, password_hash FROM users WHERE login = %s", (login,))
        user = await cursor.fetchone()
    conn.close()
    return user
 
# Аутентификация пользователя
async def authenticate_user(login: str, password: str):
    user = await get_user(login)
    if not user:
        return False
    if not verify_password(password, user[1]):
        return False
    return user
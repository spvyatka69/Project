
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
    user = ['test@test.ru' , 'pass1234']
    # conn = await get_db()
    # async with conn.cursor() as cursor:
    #    await cursor.execute("SELECT login, password_hash FROM users WHERE login = %s", (login,))
    #    user = await cursor.fetchone()
    # conn.close()
    return user
 
# Аутентификация пользователя
async def authenticate_user(login: str, password: str):
    user = await get_user(login)
    if not user:
        return False
    # Здесь просто можно сравнить password и user[1]
    # if not verify_password(password, user[1]):
    if not password == user[1]:
        return False
    return user

# Главная страница с формой авторизации
@app.get("/", response_class=HTMLResponse)
async def login_page(request: Request):
    # Простая HTML форма, можно вынести в шаблон
    html_content = """
    <html>
        <head>
            <title>Login</title>
        </head>
        <body>
            <h2>Login</h2>
            <form id="loginForm">
                <input type="text" name="login" placeholder="Login" required><br>
                <input type="password" name="password" placeholder="Password" required><br>
                <button type="submit">Login</button>
            </form>
            <div id="message"></div>

            <script>
                document.getElementById('loginForm').addEventListener('submit', async (e) => {
                    e.preventDefault();
                    const formData = new FormData(e.target);
                    const response = await fetch('/login', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/x-www-form-urlencoded',
                        },
                        body: new URLSearchParams(formData)
                    });

                    const result = await response.json();

                    if (response.ok) {
                        // Сохраняем токен в LocalStorage
                        localStorage.setItem('jwt', result.access_token);
                        // Перенаправляем на защищенную страницу
                        window.location.href = '/dashboard';
                    } else {
                        document.getElementById('message').textContent = result.detail;
                    }
                });
            </script>
        </body>
    </html>
    """
    return HTMLResponse(content=html_content)

# Эндпоинт для обработки логина
@app.post("/login")
async def login(login: str = Form(...), password: str = Form(...)):
    user = await authenticate_user(login, password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect login or password")
    # access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    # access_token = create_access_token(
    #    data={"sub": login}, expires_delta=access_token_expires
    #)
    return {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9",
    "token_type": "bearer"
     }
    # return {"access_token": access_token, "token_type": "bearer"}

# Защищенная страница (dashboard)
@app.get("/dashboard")
# Проверяем токен, но в данном примере мы просто вернем HTML, а проверку можно сделать через зависимость
# Для простоты пропустим проверку, но в реальном приложении нужно проверять JWT токен
async def dashboard(request: Request):
    html_content = """
    <html>
        <head>
            <title>Dashboard</title>
        </head>
        <body>
            <h1>Welcome to Dashboard!</h1>
                <p>This is a protected page.</p>
            </body>
        </html>
        """
    return HTMLResponse(content=html_content)

# Запуск приложения
if __name__ == "__main__":
   import uvicorn
   uvicorn.run(app, host="0.0.0.0", port=8000)
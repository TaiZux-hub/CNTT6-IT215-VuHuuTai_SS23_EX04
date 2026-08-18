""" 
luồng hoạt động tham khảo

Client
   |
   | HTTP Request
   v
AuthorizationMiddleware
   |
   |-- OPTIONS ------> Cho đi qua
   |
   |-- /health ------> Cho đi qua
   |
   |-- /auth/login --> Cho đi qua
   |
   |-- Protected API
   |       |
   |       v
   |   Lấy Bearer Token
   |       |
   |       v
   |   Decode JWT
   |       |
   |       |-- Sai/hết hạn --> 401
   |       |
   |       v
   |   Tìm User trong DB
   |       |
   |       |-- Không tồn tại --> 401
   |       |
   |       v
   |   Kiểm tra Role
   |       |
   |       |-- Không đủ quyền --> 403
   |       |
   |       v
   |   request.state.user
   |       |
   |       v
   |   Dependency
   |       |
   |       v
   |   Kiểm tra nghiệp vụ
   |       |
   |       v
   |   Service
   |       |
   |       v
   |   Database
"""

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.database import Base, SessionLocal, engine
from src.models import User
from src.routers import auth, exams, admin
from src.security import hash_password
from src.middleware.authorization import AuthorizationMiddleware


load_dotenv()


Base.metadata.create_all(bind=engine)


def create_default_admin():
    db = SessionLocal()

    try:
        username = os.getenv(
            "DEFAULT_ADMIN_USERNAME",
            "admin"
        )

        password = os.getenv(
            "DEFAULT_ADMIN_PASSWORD",
            "admin123"
        )

        admin_user = db.query(User).filter(
            User.username == username
        ).first()

        if not admin_user:
            admin_user = User(
                username=username,
                hashed_password=hash_password(password),
                role="admin",
                is_active=True
            )

            db.add(admin_user)
            db.commit()

    finally:
        db.close()


create_default_admin()


app = FastAPI(
    title="Online Exam API",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.add_middleware(
    AuthorizationMiddleware
)


app.include_router(auth.router)
app.include_router(exams.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {
        "message": "Online Exam API"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }
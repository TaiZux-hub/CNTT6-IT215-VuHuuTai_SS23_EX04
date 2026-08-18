from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserRegister(BaseModel):
    username: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class UserResponse(BaseModel):
    id: int
    username: str
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ExamCreate(BaseModel):
    title: str
    start_time: datetime


class ExamResponse(BaseModel):
    id: int
    title: str
    start_time: datetime
    locked: bool

    model_config = ConfigDict(from_attributes=True)


class ResultResponse(BaseModel):
    id: int
    user_id: int
    exam_id: int
    score: float

    model_config = ConfigDict(from_attributes=True)
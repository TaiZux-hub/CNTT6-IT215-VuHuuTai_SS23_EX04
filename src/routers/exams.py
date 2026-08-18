from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.database import get_db
from src.dependencies.auth import require_user
from src.models import User, Exam
from src.schemas import ExamResponse


router = APIRouter(
    tags=["Exams"]
)


@router.get(
    "/exams",
    response_model=list[ExamResponse]
)
def get_exams(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_user)
):
    return db.query(Exam).all()
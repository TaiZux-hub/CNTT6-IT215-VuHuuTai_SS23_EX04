from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.database import get_db
from src.dependencies.auth import require_admin
from src.models import User, Exam
from src.schemas import ExamCreate, ExamResponse, ResultResponse
from src.services.result_service import get_all_results


router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


@router.post(
    "/exams",
    response_model=ExamResponse
)
def create_exam(
    data: ExamCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    exam = Exam(
        title=data.title,
        start_time=data.start_time,
        locked=False
    )

    db.add(exam)
    db.commit()
    db.refresh(exam)

    return exam


@router.patch(
    "/exams/{exam_id}/lock",
    response_model=ExamResponse
)
def lock_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    exam = db.query(Exam).filter(
        Exam.id == exam_id
    ).first()

    if not exam:
        raise HTTPException(
            status_code=404,
            detail="Exam not found"
        )

    exam.locked = True

    db.commit()
    db.refresh(exam)

    return exam


@router.get(
    "/results",
    response_model=list[ResultResponse]
)
def get_results(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    return get_all_results(db)
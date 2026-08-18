from src.models import Result


def get_user_results(db, user_id: int):
    return db.query(Result).filter(
        Result.user_id == user_id
    ).all()


def get_all_results(db):
    return db.query(Result).all()
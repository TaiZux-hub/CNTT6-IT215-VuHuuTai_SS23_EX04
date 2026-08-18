from src.models import User
from src.security import hash_password, verify_password


def get_user_by_username(db, username: str):
    return db.query(User).filter(
        User.username == username
    ).first()


def create_user(db, username: str, password: str):
    user = User(
        username=username,
        hashed_password=hash_password(password),
        role="user",
        is_active=True
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def authenticate_user(db, username: str, password: str):
    user = get_user_by_username(db, username)

    if not user:
        return None

    if not verify_password(
        password,
        user.hashed_password
    ):
        return None

    if not user.is_active:
        return None

    return user
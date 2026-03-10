from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.db.base import SessionLocal
from app.models.user import User


def seed_admin() -> None:
    db: Session = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                hashed_password=get_password_hash("admin"),
                is_active=1,
                is_superuser=1,
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_admin()


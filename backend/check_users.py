from sqlmodel import Session, create_engine, select
from app.models import User
import os

DATABASE_URL = "sqlite:///./dev.db"
engine = create_engine(DATABASE_URL)

with Session(engine) as session:
    users = session.exec(select(User)).all()
    print(f"{'ID':<5} {'Name':<20} {'Role':<10} {'Phone'}")
    print("-" * 50)
    for u in users:
        print(f"{u.id:<5} {u.name:<20} {u.role:<10} {u.phone_number}")

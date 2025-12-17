from sqlmodel import Session, select, create_engine
from app.models import User

# Connect to DB
engine = create_engine("sqlite:///dev.db")

with Session(engine) as session:
    users = session.exec(select(User)).all()
    print(f"Total Users: {len(users)}")
    print("-" * 30)
    for u in users:
        print(f"ID: {u.id} | Name: {u.name} | Role: {u.role} | Email: {u.email} | Phone: {u.phone_number}")

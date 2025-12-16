from sqlmodel import Session, select, create_engine
from app.models import Chit, PayoutSchedule, PayoutTemplate, PayoutTemplateItem, User

DATABASE_URL = "sqlite:///c:/Users/SAI CHAITHANYA/Desktop/chit/chit_management/dev.db" # Using absolute path to be sure
engine = create_engine(DATABASE_URL)

def check_db():
    with Session(engine) as session:
        # Check latest Chit
        chit = session.exec(select(Chit).order_by(Chit.id.desc())).first()
        if not chit:
            print("No chits found.")
            return

        print(f"Latest Chit ID: {chit.id}, Title: {chit.title}")
        print(f"Template ID: {chit.template_id}")
        
        # Check Schedule
        schedules = session.exec(select(PayoutSchedule).where(PayoutSchedule.chit_id == chit.id).order_by(PayoutSchedule.month_index)).all()
        print(f"\n--- Schedule for Chit {chit.id} ---")
        for s in schedules:
            print(f"Month {s.month_index}: {s.payout_amount}")
            
        # Check Template
        if chit.template_id:
            items = session.exec(select(PayoutTemplateItem).where(PayoutTemplateItem.template_id == chit.template_id).order_by(PayoutTemplateItem.month_index)).all()
            print(f"\n--- Template {chit.template_id} Items ---")
            for i in items:
                print(f"Month {i.month_index}: {i.payout_amount}")

if __name__ == "__main__":
    check_db()

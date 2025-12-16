from sqlmodel import Session, select, create_engine
from app.models import Chit, PayoutSchedule, PayoutTemplate, PayoutTemplateItem

DATABASE_URL = "sqlite:///c:/Users/SAI CHAITHANYA/Desktop/chit/chit_management/dev.db"
engine = create_engine(DATABASE_URL)

amounts = [
    80000, 81500, 83000, 84500, 86000, 87500, 89000, 90500, 92000, 93500,
    95000, 96500, 99000, 102000, 105000, 108000, 111000, 114000, 117000, 120000
]

def fix_db():
    with Session(engine) as session:
        # 1. Update Template 1
        tmpl = session.get(PayoutTemplate, 1)
        if tmpl:
            print(f"Updating Template 1: {tmpl.name}")
            # Update items
            items = session.exec(select(PayoutTemplateItem).where(PayoutTemplateItem.template_id == 1).order_by(PayoutTemplateItem.month_index)).all()
            for idx, item in enumerate(items):
                if idx < len(amounts):
                    item.payout_amount = amounts[idx]
                    session.add(item)
            # Update total
            tmpl.total_amount = 100000 # Correct total (nominal)
            session.add(tmpl)
        
        # 2. Update Chit 4 (Latest)
        chit = session.exec(select(Chit).order_by(Chit.id.desc())).first()
        if chit:
            print(f"Updating Chit {chit.id}: {chit.title}")
            chit.total_amount = 100000
            session.add(chit)
            
            # Update Schedule
            schedules = session.exec(select(PayoutSchedule).where(PayoutSchedule.chit_id == chit.id).order_by(PayoutSchedule.month_index)).all()
            for idx, sched in enumerate(schedules):
                if idx < len(amounts):
                    sched.payout_amount = amounts[idx]
                    session.add(sched)
        
        session.commit()
        print("Database updated successfully.")

if __name__ == "__main__":
    fix_db()

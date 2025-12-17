from typing import Optional, List
from datetime import date, datetime
import os
import traceback
import logging

from dateutil.relativedelta import relativedelta
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlmodel import Session, create_engine, select

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from .models import (
    SQLModel, User, PayoutTemplate, PayoutTemplateItem, Chit,
    PayoutSchedule, ChitMembership, Payment, Payout, Notification, PasswordResetToken, UserProfile
)
from . import auth

# DB setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dev.db")
engine = create_engine(DATABASE_URL, echo=False)
SQLModel.metadata.create_all(engine)

# Scheme constants (Defaults only)
DEFAULT_MONTHLY_PAYMENT = 5_000  # Default per member per month


from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="ChitFund Backend (dev)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev only, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "type": type(exc).__name__,
            "traceback": traceback.format_exc() if os.getenv("DEBUG", "false").lower() == "true" else None
        }
    )

def add_months(orig: date, months: int) -> date:
    return orig + relativedelta(months=months)

# -----------------------
# -----------------------
# Request payloads
# -----------------------
# -----------------------
# Auth Endpoints
# -----------------------
class SignupPayload(BaseModel):
    name: str
    email: str
    password: str
    phone_number: str

@app.post("/signup", tags=["auth"])
def signup(payload: SignupPayload):
    with Session(engine) as session:
        # Check uniqueness
        if session.exec(select(User).where(User.email == payload.email)).first():
            raise HTTPException(status_code=400, detail="Email already registered")
        if session.exec(select(User).where(User.phone_number == payload.phone_number)).first():
            raise HTTPException(status_code=400, detail="Phone number already registered")
        
        hashed = auth.get_password_hash(payload.password)
        user = User(
            name=payload.name,
            email=payload.email,
            phone_number=payload.phone_number,
            password_hash=hashed,
            role="member",
            is_active=True
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return {"message": "User created successfully", "user_id": user.id}

class LoginRequest(BaseModel):
    email: str
    password: str

@app.post("/login", tags=["auth"])
def login(creds: LoginRequest):
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == creds.email)).first()
        if not user or not auth.verify_password(creds.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        if not user.is_active:
            raise HTTPException(status_code=400, detail="User account is inactive")
        
        access_token = auth.create_access_token(data={"sub": str(user.id), "role": user.role})
        return {"access_token": access_token, "token_type": "bearer", "user": user}

class ForgotPasswordPayload(BaseModel):
    email: str

@app.post("/forgot-password", tags=["auth"])
def forgot_password(payload: ForgotPasswordPayload):
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == payload.email)).first()
        if not user:
            # Return 200 to prevent user enumeration
            return {"message": "If email exists, reset link sent"}
        
        # Generate a dummy token (in real app, make something random)
        reset_token_str = "reset-" + auth.get_password_hash(user.email + str(datetime.utcnow()))[:10]
        
        # Save token
        rt = PasswordResetToken(
            user_id=user.id,
            token=reset_token_str,
            expires_at=datetime.utcnow() + relativedelta(minutes=15)
        )
        session.add(rt)
        session.commit()
        
        # In real app: send email here.
        logger.info(f"Generated reset token for {user.email}: {reset_token_str}")
        return {"message": "If email exists, reset link sent", "dev_token": reset_token_str}

class PayoutItemPayload(BaseModel):
    month_index: int
    payout_amount: int

class CreateTemplatePayload(BaseModel):
    name: str
    total_months: int = Field(default=20, ge=1)
    total_amount: int = Field(gt=0)
    monthly_contribution: int = Field(default=5000, gt=0)
    items: List[PayoutItemPayload]

class CreateChitPayload(BaseModel):
    title: str
    template_id: int
    start_date: date

class AddMemberPayload(BaseModel):
    name: str
    phone_number: str
    email: Optional[str] = None
    member_number: Optional[int] = None
    preferred_lift_month: Optional[int] = None  # new field

class RecordPaymentPayload(BaseModel):
    chit_membership_id: int
    month_index: int
    paid_amount: int
    note: Optional[str] = None
    recorded_by_user_id: Optional[int] = None

class AssignLiftPayload(BaseModel):
    month_index: int
    member_user_id: int  # user who lifted
    payout_amount: Optional[int] = None
    admin_note: Optional[str] = None

class UpdateChitPayload(BaseModel):
    title: Optional[str] = None
    # We do not allow changing template/financials of active chit easily as it breaks consistency
    start_date: Optional[date] = None

class UpdateMemberPayload(BaseModel):
    preferred_lift_month: Optional[int] = None



# -----------------------
# Profile Endpoints
# -----------------------
class UserProfilePayload(BaseModel):
    address: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None
    pan_card_number: Optional[str] = None
    bank_account_number: Optional[str] = None
    ifsc_code: Optional[str] = None

@app.get("/profile/me", tags=["profile"])
def get_my_profile(authorization: str = None):
    # In a real app, use Depends(get_current_user)
    # For now, parsing JWT manually or assuming client sends user_id for dev simplicity?
    # No, let's parse the token properly since we have auth.py.
    if not authorization:
         raise HTTPException(status_code=401, detail="Missing Token")
    
    try:
        from jose import jwt
        token = authorization.split(" ")[1]
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        user_id = int(payload.get("sub"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid Token")
        
    with Session(engine) as session:
        user = session.get(User, user_id)
        if not user:
             raise HTTPException(status_code=404, detail="User not found")
        
        # profile
        profile = session.exec(select(UserProfile).where(UserProfile.user_id == user_id)).first()
        
        return {
            "user": user, 
            "profile": profile or {}
        }

@app.put("/profile/me", tags=["profile"])
def update_my_profile(payload: UserProfilePayload, authorization: str = None):
    if not authorization:
         raise HTTPException(status_code=401, detail="Missing Token")
    
    try:
        from jose import jwt
        token = authorization.split(" ")[1]
        payload_token = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        user_id = int(payload_token.get("sub"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid Token")

    with Session(engine) as session:
        profile = session.exec(select(UserProfile).where(UserProfile.user_id == user_id)).first()
        if not profile:
            profile = UserProfile(user_id=user_id)
            session.add(profile)
        
        if payload.address is not None: profile.address = payload.address
        if payload.city is not None: profile.city = payload.city
        if payload.pincode is not None: profile.pincode = payload.pincode
        if payload.pan_card_number is not None: profile.pan_card_number = payload.pan_card_number
        if payload.bank_account_number is not None: profile.bank_account_number = payload.bank_account_number
        if payload.ifsc_code is not None: profile.ifsc_code = payload.ifsc_code
        
        profile.updated_at = datetime.utcnow()
        session.add(profile)
        session.commit()
        session.refresh(profile)
        return {"profile": profile}

# -----------------------
# Scheme info endpoints
# -----------------------
@app.get("/scheme", tags=["info"])
def get_scheme():
    """
    Returns the fixed scheme: per-member monthly payment and payout schedule.
    """
    # Just return the defaults as reference
    payouts = [
        # Example data
        {"month": 1, "amount": 80000},
        {"month": 20, "amount": 120000}
    ]
    return {
        "default_monthly_payment": DEFAULT_MONTHLY_PAYMENT,
        "note": "Actual values are now defined per template/chit."
    }

class AddExistingMemberPayload(BaseModel):
    user_id: int
    member_number: Optional[int] = None
    preferred_lift_month: Optional[int] = None

# -----------------------
# Helpers
# -----------------------
def assert_organizer_exists(organizer_id: int, session: Session):
    u = session.get(User, organizer_id)
    if not u or u.role != "organizer":
        raise HTTPException(status_code=403, detail="Organizer not found or not organizer")
    return u

# -----------------------
# Dev seed endpoints
# -----------------------
@app.post("/seed-organizer", tags=["dev"])
def seed_organizer(name: str = "Dad Organizer", phone_number: str = "9999999999", email: Optional[str] = None):
    with Session(engine) as session:
        u = User(name=name, phone_number=phone_number, email=email, role="organizer")
        session.add(u)
        session.commit()
        session.refresh(u)
        return {"organizer": u}

@app.post("/organizer/{organizer_id}/seed-template-dev", tags=["dev"])
def seed_template_dev(organizer_id: int):
    amounts = [
        80000,81500,83000,84500,86000,87500,89000,90500,92000,93500,
        95000,96500,99000,102000,105000,108000,111000,114000,117000,120000
    ]
    if len(amounts) != 20:
        raise HTTPException(status_code=500, detail="Expected 20 amounts")
    # total = sum(amounts) # INCORRECT: This makes it a 19L chit. User wants 1L chit.
    total = 100000
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        tmpl = PayoutTemplate(name="Dev-Seed-1L-20m", total_months=20, total_amount=total, monthly_contribution=5000, created_by=organizer_id)
        session.add(tmpl)
        session.commit()
        session.refresh(tmpl)
        for idx, amt in enumerate(amounts, start=1):
            item = PayoutTemplateItem(template_id=tmpl.id, month_index=idx, payout_amount=amt)
            session.add(item)
        session.commit()
        items = session.exec(select(PayoutTemplateItem).where(PayoutTemplateItem.template_id == tmpl.id).order_by(PayoutTemplateItem.month_index)).all()
        return {"template": tmpl, "items_count": len(items)}

# -----------------------
# Template endpoints
# -----------------------
@app.post("/organizer/{organizer_id}/templates", tags=["organizer"])
def create_template(organizer_id: int, payload: CreateTemplatePayload):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        if len(payload.items) != payload.total_months:
            raise HTTPException(status_code=400, detail="items length must equal total_months")
        # Validation removed: Payouts sum does NOT need to equal Total Amount (Chit Value)
        # s = sum(i.payout_amount for i in payload.items)
        # if s != payload.total_amount:
        #    raise HTTPException(status_code=400, detail=f"sum of items ({s}) != total_amount ({payload.total_amount})")

        tmpl = PayoutTemplate(
            name=payload.name, 
            total_months=payload.total_months, 
            total_amount=payload.total_amount, 
            monthly_contribution=payload.monthly_contribution,
            created_by=organizer_id
        )
        session.add(tmpl)
        session.commit()
        session.refresh(tmpl)
        for it in payload.items:
            item = PayoutTemplateItem(template_id=tmpl.id, month_index=it.month_index, payout_amount=it.payout_amount)
            session.add(item)
        session.commit()
        items = session.exec(select(PayoutTemplateItem).where(PayoutTemplateItem.template_id == tmpl.id).order_by(PayoutTemplateItem.month_index)).all()
        return {"template": tmpl, "items": items}

@app.get("/organizer/{organizer_id}/templates", tags=["organizer"])
def list_templates(organizer_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        rows = session.exec(select(PayoutTemplate).where(PayoutTemplate.created_by == organizer_id)).all()
        return {"templates": rows}

# -----------------------
# Chit creation
# -----------------------
@app.post("/organizer/{organizer_id}/chits", tags=["organizer"])
def create_chit(organizer_id: int, payload: CreateChitPayload):
    try:
        with Session(engine) as session:
            assert_organizer_exists(organizer_id, session)
            tmpl = session.get(PayoutTemplate, payload.template_id)
            if not tmpl:
                raise HTTPException(status_code=404, detail="Template not found")
            
            logger.info(f"Creating chit with template_id={tmpl.id}, title={payload.title}")
            
            chit = Chit(
                title=payload.title, 
                template_id=tmpl.id, 
                total_amount=tmpl.total_amount, 
                total_months=tmpl.total_months, 
                monthly_contribution=tmpl.monthly_contribution,
                start_date=payload.start_date, 
                organizer_id=organizer_id
            )
            session.add(chit)
            session.commit()
            session.refresh(chit)
            
            logger.info(f"Chit created with id={chit.id}")
            
            items = session.exec(select(PayoutTemplateItem).where(PayoutTemplateItem.template_id == tmpl.id).order_by(PayoutTemplateItem.month_index)).all()
            if len(items) != tmpl.total_months:
                raise HTTPException(status_code=500, detail=f"Template items mismatch: expected {tmpl.total_months}, found {len(items)}")
            
            logger.info(f"Creating {len(items)} payout schedule items")
            
            for it in items:
                due = add_months(payload.start_date, it.month_index - 1)
                ps = PayoutSchedule(
                    chit_id=chit.id, 
                    month_index=it.month_index, 
                    payout_amount=it.payout_amount, 
                    due_date=due
                )
                session.add(ps)
            
            session.commit()
            schedule = session.exec(select(PayoutSchedule).where(PayoutSchedule.chit_id == chit.id).order_by(PayoutSchedule.month_index)).all()
            logger.info(f"Successfully created chit with {len(schedule)} schedule items")
            return {"chit": chit, "schedule_count": len(schedule)}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating chit: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/organizer/{organizer_id}/chits", tags=["organizer"])
def list_chits(organizer_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        rows = session.exec(select(Chit).where(Chit.organizer_id == organizer_id)).all()
        return {"chits": rows}

@app.get("/organizer/{organizer_id}/users/search", tags=["organizer"])
def search_users(organizer_id: int, q: str = ""):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        
        query = select(User).where(User.role == "member")
        
        if q:
            # Flexible search: Name or Phone
            query = query.where(
                (User.name.contains(q)) | (User.phone_number.contains(q))
            )
        else:
            # If no query, return recent members (limit 50)
            query = query.limit(50)
            
        users = session.exec(query).all()
        return {"users": users, "count": len(users)}

@app.post("/organizer/{organizer_id}/chits/{chit_id}/members/existing", tags=["organizer"])
def add_existing_member(organizer_id: int, chit_id: int, payload: AddExistingMemberPayload):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
             raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
             raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")

        user = session.get(User, payload.user_id)
        if not user:
             raise HTTPException(status_code=404, detail="User not found")
        
        # Check if already a member
        existing = session.exec(select(ChitMembership).where(
            ChitMembership.chit_id == chit_id,
            ChitMembership.user_id == payload.user_id
        )).first()
        if existing:
             raise HTTPException(status_code=400, detail="User is already a member of this chit")
        
        # Validate lift month
        pref = payload.preferred_lift_month
        if pref is not None and not (1 <= pref <= chit.total_months):
            raise HTTPException(status_code=400, detail="preferred_lift_month out of range")

        membership = ChitMembership(
            chit_id=chit_id, 
            user_id=user.id, 
            member_number=payload.member_number,
            preferred_lift_month=pref
        )
        session.add(membership)
        session.commit()
        session.refresh(membership)
        
        return {"membership": membership}

@app.get("/organizer/{organizer_id}/chits/{chit_id}", tags=["organizer"])
def get_chit(organizer_id: int, chit_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")
        return {"chit": chit}

@app.put("/organizer/{organizer_id}/chits/{chit_id}", tags=["organizer"])
def update_chit(organizer_id: int, chit_id: int, payload: UpdateChitPayload):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")
        
        if payload.title:
            chit.title = payload.title
        if payload.start_date:
            chit.start_date = payload.start_date
            # Note: Changing start_date should ideally recalibrate schedule dates, 
            # but for simplicity we are just updating the metadata here or we would need to run logic to update future due_dates.
            # Real implementation should update schedule due_dates.
            
        session.add(chit)
        session.commit()
        session.refresh(chit)
        return {"chit": chit}

# -----------------------
# Member management (members can state preferred lift month)
# -----------------------
@app.delete("/organizer/{organizer_id}/chits/{chit_id}/members/{membership_id}", tags=["organizer"])
def delete_member(organizer_id: int, chit_id: int, membership_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")
        
        membership = session.get(ChitMembership, membership_id)
        if not membership:
            raise HTTPException(status_code=404, detail="Membership not found")
        if membership.chit_id != chit_id:
            raise HTTPException(status_code=400, detail="Membership does not belong to this chit")
        
        # Optional: Check if payments exist and prevent delete? 
        # For now, we allow delete and cascade might handle or fail depending on DB setup. 
        # Given we use SQLModel default, might need manual cleanup if no cascade. 
        # Safest: delete payments first.
        session.exec(select(Payment).where(Payment.chit_membership_id == membership_id)).all()
        # Actually, let's just delete the membership. If FK constraints fail, we catch exception.
        
        session.delete(membership)
        session.commit()
        return {"message": "Member removed successfully"}
@app.post("/organizer/{organizer_id}/chits/{chit_id}/add-member", tags=["organizer"])
def add_member(organizer_id: int, chit_id: int, payload: AddMemberPayload):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        
        # Build query for existing user logic (phone OR email)
        filters = [User.phone_number == payload.phone_number]
        if payload.email:
            filters.append(User.email == payload.email)
        
        # Use sqlmodel.or_ for the OR condition
        from sqlmodel import or_ 
        user = session.exec(select(User).where(or_(*filters))).first()
        
        if user:
            # ensure the role is at least member and update missing info
            if user.role != "member":
                user.role = "member"
            if payload.email and not user.email:
                user.email = payload.email
            if payload.name and user.name != payload.name:
                user.name = payload.name
            session.add(user)
            session.commit()
            session.refresh(user)
        else:
            user = User(
                name=payload.name,
                phone_number=payload.phone_number,
                email=payload.email,
                role="member",
            )
            session.add(user)
            session.add(user)
            session.commit()
            session.refresh(user)
        # check preferred_lift_month validity
        pref = payload.preferred_lift_month
        if pref is not None and not (1 <= pref <= chit.total_months):
            raise HTTPException(status_code=400, detail="preferred_lift_month out of range")
        # create membership with preferred_lift_month
        membership = ChitMembership(chit_id=chit_id, user_id=user.id, member_number=payload.member_number, preferred_lift_month=pref)
        session.add(membership)
        session.commit()
        session.refresh(membership)
        # Manual dict construction to avoid serialization issues
        member_dict = {
            "id": user.id,
            "name": user.name, 
            "phone_number": user.phone_number,
            "email": user.email,
            "role": user.role
        }
        return {"member": member_dict, "membership": membership}

@app.get("/organizer/{organizer_id}/chits/{chit_id}/members", tags=["organizer"])
def list_chit_members(organizer_id: int, chit_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")
        memberships = session.exec(select(ChitMembership).where(ChitMembership.chit_id == chit_id)).all()
        members = []
        for membership in memberships:
            user = session.get(User, membership.user_id)
            # Fetch payments for this member
            payments = session.exec(select(Payment).where(Payment.chit_membership_id == membership.id).order_by(Payment.month_index)).all()
            
            # Fetch payout/lift info
            payout = session.exec(select(Payout).where(
                Payout.chit_id == chit_id,
                Payout.member_user_id == membership.user_id
            )).first()
            
            # Auto-calculate from preferred_lift_month if no official payout record
            if not payout and membership.preferred_lift_month:
                schedule = session.exec(select(PayoutSchedule).where(
                    PayoutSchedule.chit_id == chit_id,
                    PayoutSchedule.month_index == membership.preferred_lift_month
                )).first()
                if schedule:
                    # Create a mock/virtual payout object for display
                    payout = {
                        "payout_amount": schedule.payout_amount,
                        "payout_date": None # Indicates scheduled/projected
                    }

            members.append({
                "membership": membership, 
                "user": user, 
                "payments": payments,
                "payout": payout # Return full payout object or virtual one
            })
        return {"members": members, "count": len(members)}

@app.delete("/organizer/{organizer_id}/chits/{chit_id}", tags=["organizer"])
def delete_chit(organizer_id: int, chit_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")
            
        # Manually delete related records to be safe (if cascades aren't perfect)
        # 1. Payments (via memberships)
        memberships = session.exec(select(ChitMembership).where(ChitMembership.chit_id == chit_id)).all()
        for m in memberships:
            session.exec(select(Payment).where(Payment.chit_membership_id == m.id)).all() # logic check only
            # Bulk delete payments for this member
            statement = select(Payment).where(Payment.chit_membership_id == m.id)
            payments_to_del = session.exec(statement).all()
            for p in payments_to_del:
                session.delete(p)
                
        # 2. Payouts
        payouts = session.exec(select(Payout).where(Payout.chit_id == chit_id)).all()
        for p in payouts:
            session.delete(p)
            
        # 3. Schedule
        schedules = session.exec(select(PayoutSchedule).where(PayoutSchedule.chit_id == chit_id)).all()
        for s in schedules:
            session.delete(s)
            
        # 4. Memberships
        for m in memberships:
            session.delete(m)
            
        # 5. The Chit itself
        session.delete(chit)
        session.commit()
        
        return {"message": "Chit and all related data deleted successfully"}

@app.get("/organizer/{organizer_id}/chits/{chit_id}/schedule", tags=["organizer"])
def get_chit_schedule(organizer_id: int, chit_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")
        schedule = session.exec(select(PayoutSchedule).where(PayoutSchedule.chit_id == chit_id).order_by(PayoutSchedule.month_index)).all()
        return {"schedule": schedule, "chit": chit}

# -----------------------
# Assign lift (assign which member gets the payout for a month)
# -----------------------
@app.post("/organizer/{organizer_id}/chits/{chit_id}/assign-lift", tags=["organizer"])
def assign_lift(organizer_id: int, chit_id: int, payload: AssignLiftPayload):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")
        if not (1 <= payload.month_index <= chit.total_months):
            raise HTTPException(status_code=400, detail="Invalid month_index for this chit")
        
        # Check if member is part of this chit
        membership = session.exec(
            select(ChitMembership).where(
                ChitMembership.chit_id == chit_id,
                ChitMembership.user_id == payload.member_user_id
            )
        ).first()
        if not membership:
            raise HTTPException(status_code=404, detail="Member not found in this chit")
        
        # Get the schedule for this month to determine payout amount
        schedule = session.exec(
            select(PayoutSchedule).where(
                PayoutSchedule.chit_id == chit_id,
                PayoutSchedule.month_index == payload.month_index
            )
        ).first()
        if not schedule:
            raise HTTPException(status_code=404, detail="Schedule not found for this month")
        
        payout_amount = payload.payout_amount or schedule.payout_amount
        
        # Check if payout already exists for this month
        existing_payout = session.exec(
            select(Payout).where(
                Payout.chit_id == chit_id,
                Payout.month_index == payload.month_index
            )
        ).first()
        
        if existing_payout:
            # Update existing payout
            existing_payout.member_user_id = payload.member_user_id
            existing_payout.payout_amount = payout_amount
            existing_payout.payout_date = datetime.utcnow()
            existing_payout.admin_note = payload.admin_note
            session.add(existing_payout)
            session.commit()
            session.refresh(existing_payout)
            
            # Update membership assigned_lift_month
            membership.assigned_lift_month = payload.month_index
            session.add(membership)
            session.commit()
            
            return {"payout": existing_payout, "message": "Payout updated"}
        else:
            # Create new payout
            payout = Payout(
                chit_id=chit_id,
                month_index=payload.month_index,
                member_user_id=payload.member_user_id,
                payout_amount=payout_amount,
                payout_date=datetime.utcnow(),
                admin_note=payload.admin_note
            )
            session.add(payout)
            
            # Update membership assigned_lift_month
            membership.assigned_lift_month = payload.month_index
            session.add(membership)
            
            session.commit()
            session.refresh(payout)
            
            # Create notification for the member
            msg = f"You have been assigned to lift in month {payload.month_index} for chit '{chit.title}'. Payout amount: {payout_amount}."
            notif = Notification(user_id=payload.member_user_id, title="Lift assigned", message=msg)
            session.add(notif)
            session.commit()
            
            return {"payout": payout, "notification": notif}

# -----------------------
# Record payment (organizer marks payment) and notify member
# -----------------------
@app.post("/organizer/{organizer_id}/payments", tags=["organizer"])
def record_payment(organizer_id: int, payload: RecordPaymentPayload):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        membership = session.get(ChitMembership, payload.chit_membership_id)
        if not membership:
            raise HTTPException(status_code=404, detail="Membership not found")
        chit = session.get(Chit, membership.chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Associated chit not found")
        if not (1 <= payload.month_index <= chit.total_months):
            raise HTTPException(status_code=400, detail="Invalid month_index for this chit")
        payment = Payment(chit_membership_id=payload.chit_membership_id, month_index=payload.month_index, paid_amount=payload.paid_amount, note=payload.note, recorded_by_user_id=payload.recorded_by_user_id or organizer_id)
        session.add(payment)
        session.commit()
        session.refresh(payment)
        # Create notification for the member
        msg = f"Payment recorded: month {payload.month_index}, amount {payload.paid_amount} for chit '{chit.title}'."
        notif = Notification(user_id=membership.user_id, title="Payment recorded", message=msg)
        session.add(notif)
        session.commit()
        return {"payment": payment, "notification": notif}

@app.delete("/organizer/{organizer_id}/payments/{chit_membership_id}/{month_index}", tags=["organizer"])
def delete_payment(organizer_id: int, chit_membership_id: int, month_index: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        
        # Verify ownership via membership -> chit -> organizer
        membership = session.get(ChitMembership, chit_membership_id)
        if not membership:
            raise HTTPException(status_code=404, detail="Membership not found")
        
        chit = session.get(Chit, membership.chit_id)
        if not chit or chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Not authorized for this chit")

        payment = session.exec(
            select(Payment).where(
                Payment.chit_membership_id == chit_membership_id,
                Payment.month_index == month_index
            )
        ).first()

        if not payment:
            raise HTTPException(status_code=404, detail="Payment record not found")
        
        session.delete(payment)
        session.commit()
        return {"message": "Payment record deleted (unmarked as paid)"}

@app.patch("/organizer/{organizer_id}/chits/{chit_id}/members/{membership_id}", tags=["organizer"])
def update_member(organizer_id: int, chit_id: int, membership_id: int, payload: UpdateMemberPayload):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")
        
        membership = session.get(ChitMembership, membership_id)
        if not membership or membership.chit_id != chit_id:
            raise HTTPException(status_code=404, detail="Membership not found in this chit")
        
        if payload.preferred_lift_month is not None:
             if not (1 <= payload.preferred_lift_month <= chit.total_months):
                raise HTTPException(status_code=400, detail="preferred_lift_month out of range")
             membership.preferred_lift_month = payload.preferred_lift_month
        
        session.add(membership)
        session.commit()
        session.refresh(membership)
        return {"membership": membership}


@app.get("/organizer/{organizer_id}/chits/{chit_id}/payments", tags=["organizer"])
def list_chit_payments(organizer_id: int, chit_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")
        
        # Get all memberships for this chit
        memberships = session.exec(select(ChitMembership).where(ChitMembership.chit_id == chit_id)).all()
        membership_ids = [m.id for m in memberships]
        
        if not membership_ids:
            return {"payments": [], "count": 0}
        
        payments = session.exec(
            select(Payment).where(Payment.chit_membership_id.in_(membership_ids))
            .order_by(Payment.month_index, Payment.paid_on)
        ).all()
        
        return {"payments": payments, "count": len(payments)}

@app.get("/organizer/{organizer_id}/chits/{chit_id}/payouts", tags=["organizer"])
def list_chit_payouts(organizer_id: int, chit_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
        if chit.organizer_id != organizer_id:
            raise HTTPException(status_code=403, detail="Chit does not belong to this organizer")
        
        payouts = session.exec(
            select(Payout).where(Payout.chit_id == chit_id)
            .order_by(Payout.month_index)
        ).all()
        
        return {"payouts": payouts, "count": len(payouts)}

# -----------------------
# Template detail endpoints
# -----------------------
@app.get("/organizer/{organizer_id}/templates/{template_id}", tags=["organizer"])
def get_template(organizer_id: int, template_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        tmpl = session.get(PayoutTemplate, template_id)
        if not tmpl:
            raise HTTPException(status_code=404, detail="Template not found")
        if tmpl.created_by != organizer_id:
            raise HTTPException(status_code=403, detail="Template does not belong to this organizer")
        return {"template": tmpl}

@app.get("/organizer/{organizer_id}/templates/{template_id}/items", tags=["organizer"])
def get_template_items(organizer_id: int, template_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        tmpl = session.get(PayoutTemplate, template_id)
        if not tmpl:
            raise HTTPException(status_code=404, detail="Template not found")
        if tmpl.created_by != organizer_id:
            raise HTTPException(status_code=403, detail="Template does not belong to this organizer")
        items = session.exec(
            select(PayoutTemplateItem).where(PayoutTemplateItem.template_id == template_id)
            .order_by(PayoutTemplateItem.month_index)
        ).all()
        return {"template": tmpl, "items": items, "count": len(items)}

# -----------------------
# Notification endpoints
# -----------------------
@app.get("/user/{user_id}/notifications", tags=["user"])
def get_user_notifications(user_id: int, read: Optional[bool] = None):
    with Session(engine) as session:
        user = session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        query = select(Notification).where(Notification.user_id == user_id)
        if read is not None:
            query = query.where(Notification.read == read)
        query = query.order_by(Notification.created_at.desc())
        
        notifications = session.exec(query).all()
        return {"notifications": notifications, "count": len(notifications)}

@app.put("/user/{user_id}/notifications/{notification_id}/read", tags=["user"])
def mark_notification_read(user_id: int, notification_id: int):
    with Session(engine) as session:
        user = session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        notif = session.get(Notification, notification_id)
        if not notif:
            raise HTTPException(status_code=404, detail="Notification not found")
        if notif.user_id != user_id:
            raise HTTPException(status_code=403, detail="Notification does not belong to this user")
        
        notif.read = True
        session.add(notif)
        session.commit()
        session.refresh(notif)
        return {"notification": notif}

# -----------------------
# Member Dashboard Endpoints
# -----------------------
@app.get("/member/{user_id}/chits", tags=["member"])
def get_member_chits(user_id: int):
    with Session(engine) as session:
        # Get all memberships for the user
        memberships = session.exec(select(ChitMembership).where(ChitMembership.user_id == user_id)).all()
        results = []
        for m in memberships:
            chit = session.get(Chit, m.chit_id)
            results.append({
                "chit": chit,
                "membership": m
            })
        return {"chits": results, "count": len(results)}

@app.get("/member/{user_id}/chits/{chit_id}", tags=["member"])
def get_member_chit_details(user_id: int, chit_id: int):
    with Session(engine) as session:
        membership = session.exec(
            select(ChitMembership).where(
                ChitMembership.user_id == user_id, 
                ChitMembership.chit_id == chit_id
            )
        ).first()
        if not membership:
            raise HTTPException(status_code=404, detail="Membership not found")
        
        chit = session.get(Chit, chit_id)
        
        # Get Payments made by this user
        payments = session.exec(
            select(Payment).where(Payment.chit_membership_id == membership.id)
            .order_by(Payment.month_index)
        ).all()
        total_paid = sum(p.paid_amount for p in payments)
        
        # Get Payouts received by this user
        limit_payouts = session.exec(
            select(Payout).where(
                Payout.chit_id == chit_id,
                Payout.member_user_id == user_id
            )
        ).all()
        total_received = sum(p.payout_amount for p in limit_payouts)

        # Auto-calculate from preferred_lift_month if no official payout record
        if total_received == 0 and membership.preferred_lift_month:
            schedule = session.exec(select(PayoutSchedule).where(
                PayoutSchedule.chit_id == chit_id,
                PayoutSchedule.month_index == membership.preferred_lift_month
            )).first()
            if schedule:
                total_received = schedule.payout_amount
        
        return {
            "chit": chit,
            "membership": membership,
            "financials": {
                "total_paid": total_paid,
                "total_received": total_received,
                "outstanding_due": (chit.monthly_contribution * chit.total_months) - total_paid # Simple projection
            },
            "payments": payments,
            "payouts_received": limit_payouts
        }

@app.get("/member/{user_id}/chits/{chit_id}/ledger", tags=["member"])
def get_member_ledger(user_id: int, chit_id: int):
    # Similar to details but maybe more focused on transaction history
    return get_member_chit_details(user_id, chit_id)

# -----------------------
# Reporting Endpoints
# -----------------------
@app.get("/organizer/{organizer_id}/reports/overview", tags=["report"])
def get_organizer_overview(organizer_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        
        chits = session.exec(select(Chit).where(Chit.organizer_id == organizer_id)).all()
        total_chits = len(chits)
        total_value = sum(c.total_amount for c in chits)
        
        # Count total active memberships across all chits owned by organizer
        chit_ids = [c.id for c in chits]
        if not chit_ids:
            return {"total_chits": 0, "total_value": 0, "total_members": 0}
            
        members_count = session.exec(
            select(ChitMembership).where(ChitMembership.chit_id.in_(chit_ids))
        ).all()
        
        
        return {
            "total_chits": total_chits,
            "total_value": total_value,
            "total_active_memberships": len(members_count)
        }

@app.get("/organizer/{organizer_id}/chits/{chit_id}/report", tags=["report"])
def get_chit_report(organizer_id: int, chit_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
            raise HTTPException(status_code=404, detail="Chit not found")
            
        # Total expected collection vs actual
        memberships = session.exec(select(ChitMembership).where(ChitMembership.chit_id == chit_id)).all()
        membership_ids = [m.id for m in memberships]
        
        total_collected = 0
        if membership_ids:
            payments = session.exec(select(Payment).where(Payment.chit_membership_id.in_(membership_ids))).all()
            total_collected = sum(p.paid_amount for p in payments)
            
        total_payouts = 0
        payouts = session.exec(select(Payout).where(Payout.chit_id == chit_id)).all()
        total_payouts = sum(p.payout_amount for p in payouts)
        
        return {
            "chit_title": chit.title,
            "total_members": len(memberships),
            "expected_contribution_per_month": len(memberships) * chit.monthly_contribution,
            "total_collected_lifetime": total_collected,
            "total_payouts_distributed": total_payouts,
            "net_cash_flow": total_collected - total_payouts
        }

# -----------------------
# EMI Status Widgets
# -----------------------

@app.get("/organizer/{organizer_id}/chits/{chit_id}/current-month-status", tags=["organizer"])
def get_organizer_chit_status(organizer_id: int, chit_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
             raise HTTPException(status_code=404, detail="Chit not found")
        
        # 1. Determine Current Month based on Start Date
        today = date.today()
        # Simple Logic: Month index = (YearDiff * 12) + MonthDiff + 1
        # Assumes chit starts on month 1.
        delta = relativedelta(today, chit.start_date)
        current_month_index = (delta.years * 12) + delta.months + 1
        
        if current_month_index > chit.total_months:
             current_month_index = chit.total_months # Cap at max
        if current_month_index < 1:
             current_month_index = 1

        # 2. Monthly Stats
        # Expected Total: Count(Members) * Monthly Contribution
        memberships = session.exec(select(ChitMembership).where(ChitMembership.chit_id == chit_id)).all()
        total_members = len(memberships)
        expected_collection = total_members * chit.monthly_contribution
        
        # Actual Collection for this Month
        payments = session.exec(
             select(Payment).where(
                  Payment.month_index == current_month_index,
                  Payment.chit_membership_id.in_([m.id for m in memberships])
             )
        ).all()
        collected_amount = sum(p.paid_amount for p in payments)
        remaining_amount = expected_collection - collected_amount
        
        # 3. List Unpaid Members
        paid_member_ids = {p.chit_membership_id for p in payments}
        unpaid_members = []
        for m in memberships:
             if m.id not in paid_member_ids:
                  user = session.get(User, m.user_id)
                  unpaid_members.append({
                       "membership_id": m.id,
                       "name": user.name if user else "Unknown",
                       "phone": user.phone_number if user else ""
                  })
        
        return {
             "current_month_index": current_month_index,
             "month_name": add_months(chit.start_date, current_month_index - 1).strftime("%B %Y"),
             "total_expected": expected_collection,
             "total_collected": collected_amount,
             "remaining_amount": remaining_amount,
             "unpaid_members": unpaid_members,
             "unpaid_count": len(unpaid_members)
        }

@app.get("/organizer/{organizer_id}/chits/{chit_id}/monthly-summary", tags=["organizer"])
def get_organizer_chit_monthly_summary(organizer_id: int, chit_id: int):
    with Session(engine) as session:
        assert_organizer_exists(organizer_id, session)
        chit = session.get(Chit, chit_id)
        if not chit:
             raise HTTPException(status_code=404, detail="Chit not found")
        
        # Determine Current Month
        today = date.today()
        # Ensure we handle dates properly (same logic as before)
        delta = relativedelta(today, chit.start_date)
        current_month_index = (delta.years * 12) + delta.months + 1
        
        # We want to show history up to current month (or total months if completed)
        limit_month = min(current_month_index, chit.total_months)
        if limit_month < 1: limit_month = 1  # Show at least month 1 if future start
        
        memberships = session.exec(select(ChitMembership).where(ChitMembership.chit_id == chit_id)).all()
        total_members = len(memberships)
        monthly_expected = total_members * chit.monthly_contribution
        
        summary_list = []
        
        # Pre-fetch all payments for this chit to minimize queries inside loop
        membership_ids = [m.id for m in memberships]
        all_payments = []
        if membership_ids:
             all_payments = session.exec(
                  select(Payment).where(Payment.chit_membership_id.in_(membership_ids))
             ).all()
        
        # Index payments by (month_index, membership_id) for fast lookup
        payments_map = {(p.month_index, p.chit_membership_id): p for p in all_payments}
        
        # Iterate from month 1 to limit_month (inclusive)
        # Note: Or should we show ALL months (future too)? User said "month 1 to until data".
        # Let's show up to current month for "real-time status" focus, maybe +1 for upcoming?
        # User request: "list of all months from month 1 to until data" -> implied "until now" or "until useful data"
        # Let's stick to 1..current_month_index
        
        for m_idx in range(1, limit_month + 1):
             month_date = add_months(chit.start_date, m_idx - 1)
             
             # Calculate Collected for this month
             collected_amount = 0
             unpaid_members = []
             paid_members = []
             
             for m in memberships:
                  if (m_idx, m.id) in payments_map:
                       payment = payments_map[(m_idx, m.id)]
                       collected_amount += payment.paid_amount
                       user = session.get(User, m.user_id) 
                       paid_members.append({
                            "membership_id": m.id,
                            "name": user.name if user else "Unknown",
                            "phone": user.phone_number if user else "",
                            "paid_on": payment.paid_on,
                            "amount": payment.paid_amount
                       })
                  else:
                       # This member has not paid for this month
                       user = session.get(User, m.user_id) 
                       unpaid_members.append({
                            "membership_id": m.id,
                            "name": user.name if user else "Unknown",
                            "phone": user.phone_number if user else ""
                       })
             
             summary_list.append({
                  "month_index": m_idx,
                  "month_name": month_date.strftime("%B %Y"),
                  "expected_amount": monthly_expected,
                  "collected_amount": collected_amount,
                  "pending_amount": monthly_expected - collected_amount,
                  "status": "Completed" if collected_amount >= monthly_expected else "Pending",
                  "unpaid_members": unpaid_members,
                  "paid_members": paid_members
             })
             
        # Reverse order needed? "month 1 to until data" usually implies Ascending. 
        # But for "last month emi" visibility, maybe Descending is better? 
        # API will return Ascending (1..N). Frontend can sort.
        
        return {"summary": summary_list}

@app.get("/member/{user_id}/chits/{chit_id}/current-month-status", tags=["member"])
def get_member_chit_status(user_id: int, chit_id: int):
    with Session(engine) as session:
        # 1. Determine Current Month
        chit = session.get(Chit, chit_id)
        if not chit:
             raise HTTPException(status_code=404, detail="Chit not found")
        
        today = date.today()
        delta = relativedelta(today, chit.start_date)
        current_month_index = (delta.years * 12) + delta.months + 1
        
        if current_month_index > chit.total_months:
             current_month_index = chit.total_months
        if current_month_index < 1:
             current_month_index = 1
             
        # 2. Check My Status for Current Month
        membership = session.exec(select(ChitMembership).where(ChitMembership.user_id == user_id, ChitMembership.chit_id == chit_id)).first()
        if not membership:
             raise HTTPException(status_code=404, detail="Membership not found")
             
        current_payment = session.exec(
             select(Payment).where(
                  Payment.chit_membership_id == membership.id,
                  Payment.month_index == current_month_index
             )
        ).first()
        
        status = "Paid" if current_payment else "Not Paid"
        
        # 3. Calculate Overdue (Previous months not paid)
        # Check all months from 1 to current_month_index - 1
        all_payments = session.exec(
             select(Payment).where(
                  Payment.chit_membership_id == membership.id,
                  Payment.month_index < current_month_index
             )
        ).all()
        
        paid_indices = {p.month_index for p in all_payments}
        overdue_months = []
        for m_idx in range(1, current_month_index):
             if m_idx not in paid_indices:
                 overdue_months.append({
                      "month_index": m_idx,
                      "due_date": add_months(chit.start_date, m_idx - 1).strftime("%b %Y")
                 })
                 
        return {
             "current_month_index": current_month_index,
             "month_label": add_months(chit.start_date, current_month_index - 1).strftime("%B %Y"),
             "status": status,
             "amount_due": chit.monthly_contribution if status == "Not Paid" else 0,
             "overdue_months": overdue_months,
             "overdue_count": len(overdue_months)
        }


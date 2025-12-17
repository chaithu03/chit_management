from typing import Optional, List
from datetime import datetime, date
from sqlmodel import SQLModel, Field, Relationship

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    phone_number: str
    email: Optional[str] = None
    role: str = Field(default="member")  # 'organizer' or 'member'
    password_hash: str = Field(default="hashed_placeholder") 
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PasswordResetToken(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    token: str
    expires_at: datetime
    used: bool = Field(default=False)

class UserProfile(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", unique=True)
    address: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None
    pan_card_number: Optional[str] = None
    bank_account_number: Optional[str] = None
    ifsc_code: Optional[str] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class PayoutTemplate(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    total_months: int = Field(default=20)
    total_amount: int
    monthly_contribution: int = Field(default=5000) # Flexible constant per chit
    created_by: Optional[int] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    items: List["PayoutTemplateItem"] = Relationship(back_populates="template")

class PayoutTemplateItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    template_id: int = Field(foreign_key="payouttemplate.id")
    month_index: int
    payout_amount: int
    template: Optional[PayoutTemplate] = Relationship(back_populates="items")

class Chit(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    template_id: int = Field(foreign_key="payouttemplate.id")
    total_amount: int
    total_months: int = Field(default=20)
    monthly_contribution: int = Field(default=5000) # Copied from template for history
    start_date: date
    organizer_id: int = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    schedule: List["PayoutSchedule"] = Relationship(back_populates="chit")

class PayoutSchedule(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    chit_id: int = Field(foreign_key="chit.id")
    month_index: int
    payout_amount: int
    due_date: Optional[date] = None
    chit: Optional[Chit] = Relationship(back_populates="schedule")

class ChitMembership(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    chit_id: int = Field(foreign_key="chit.id")
    user_id: int = Field(foreign_key="user.id")
    member_number: Optional[int] = None
    join_date: date = Field(default_factory=date.today)
    status: str = Field(default="active")
    # Business-specific fields:
    preferred_lift_month: Optional[int] = Field(default=None, description="Member's preferred month to lift (1..N)")
    assigned_lift_month: Optional[int] = Field(default=None, description="Month when organizer assigned this member as the lifter")

class Payment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    chit_membership_id: int = Field(foreign_key="chitmembership.id")
    month_index: int
    paid_amount: int
    paid_on: datetime = Field(default_factory=datetime.utcnow)
    recorded_by_user_id: Optional[int] = Field(default=None)
    note: Optional[str] = None

class Payout(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    chit_id: int = Field(foreign_key="chit.id")
    month_index: int
    member_user_id: int = Field(foreign_key="user.id")
    payout_amount: int
    payout_date: Optional[datetime] = None
    admin_note: Optional[str] = None

class Notification(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    title: str
    message: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    read: bool = Field(default=False)

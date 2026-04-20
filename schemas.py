from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# Users
class UserCreate(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    is_subscribed: bool
    subscription_type: Optional[str]
    charity_id: Optional[int]
    charity_percent: float

    class Config:
        from_attributes = True

# Subscription
class SubscriptionUpdate(BaseModel):
    subscription_type: str # 'monthly' or 'yearly' or None to cancel
    charity_id: int
    charity_percent: float

# Scores
class ScoreCreate(BaseModel):
    score_value: int
    date: datetime

class ScoreResponse(BaseModel):
    id: int
    score_value: int
    date: datetime

    class Config:
        from_attributes = True

# Charities
class CharityCreate(BaseModel):
    name: str
    description: str
    image_url: Optional[str] = None

class CharityResponse(BaseModel):
    id: int
    name: str
    description: str
    image_url: Optional[str] = None
    funds_raised: float

    class Config:
        from_attributes = True

# Draws
class DrawCreate(BaseModel):
    month: str

class DrawResponse(BaseModel):
    id: int
    month: str
    winning_numbers: Optional[str] = None
    is_published: bool
    prize_pool_total: float
    jackpot_rollover: float

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

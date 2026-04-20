from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(String, default="user") # 'user' or 'admin'
    
    is_subscribed = Column(Boolean, default=False)
    subscription_type = Column(String, nullable=True) # 'monthly' or 'yearly'
    
    charity_id = Column(Integer, ForeignKey("charities.id"), nullable=True)
    charity_percent = Column(Float, default=10.0)
    
    scores = relationship("Score", back_populates="user")
    charity = relationship("Charity")

class Score(Base):
    __tablename__ = "scores"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    score_value = Column(Integer) # Stableford 1-45
    date = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="scores")

class Charity(Base):
    __tablename__ = "charities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(String)
    image_url = Column(String, nullable=True)
    funds_raised = Column(Float, default=0.0)

class Draw(Base):
    __tablename__ = "draws"

    id = Column(Integer, primary_key=True, index=True)
    month = Column(String) # e.g., '2026-03'
    winning_numbers = Column(String, nullable=True) # e.g. "12,34,45,2,8"
    is_published = Column(Boolean, default=False)
    prize_pool_total = Column(Float, default=0.0)
    jackpot_rollover = Column(Float, default=0.0)

class DrawWinner(Base):
    __tablename__ = "draw_winners"

    id = Column(Integer, primary_key=True, index=True)
    draw_id = Column(Integer, ForeignKey("draws.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    match_type = Column(Integer) # 3, 4, or 5
    prize_amount = Column(Float, default=0.0)
    is_verified = Column(Boolean, default=False)
    
    user = relationship("User")
    draw = relationship("Draw")


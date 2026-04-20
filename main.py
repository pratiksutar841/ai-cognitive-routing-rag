from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import desc
from database import engine, Base, get_db
import models, schemas, auth, draw_engine
from datetime import timedelta
import os

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Digital Heroes API")

# Ensure static and templates directories exist check
os.makedirs("static/css", exist_ok=True)
os.makedirs("static/js", exist_ok=True)
os.makedirs("templates", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# --- AUTHENTICATION --- #
@app.post("/api/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = auth.get_password_hash(user.password)
    new_user = models.User(email=user.email, password_hash=hashed_password)
    
    # Make first user admin for convenience in testing
    if db.query(models.User).count() == 0:
        new_user.role = "admin"
        
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/api/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

# --- USER PROFILE & SUBSCRIPTION --- #
@app.get("/api/users/me", response_model=schemas.UserResponse)
def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

@app.post("/api/users/subscribe", response_model=schemas.UserResponse)
def subscribe(sub: schemas.SubscriptionUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    current_user.is_subscribed = sub.subscription_type is not None
    current_user.subscription_type = sub.subscription_type
    current_user.charity_id = sub.charity_id
    current_user.charity_percent = sub.charity_percent
    db.commit()
    db.refresh(current_user)
    return current_user

# --- SCORES --- #
@app.post("/api/scores", response_model=schemas.ScoreResponse)
def enter_score(score: schemas.ScoreCreate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    if not current_user.is_subscribed:
        raise HTTPException(status_code=403, detail="Must be subscribed to enter scores")
    if score.score_value < 1 or score.score_value > 45:
        raise HTTPException(status_code=400, detail="Score must be between 1 and 45")
    
    # Check duplicate date
    existing = db.query(models.Score).filter(models.Score.user_id == current_user.id, models.Score.date == score.date).first()
    if existing:
        raise HTTPException(status_code=400, detail="A score already exists for this date. Only 1 per date.")

    # Rolling logic: maintain only 5 scores
    count = db.query(models.Score).filter(models.Score.user_id == current_user.id).count()
    if count >= 5:
        # Delete oldest
        oldest = db.query(models.Score).filter(models.Score.user_id == current_user.id).order_by(models.Score.date).first()
        db.delete(oldest)

    new_score = models.Score(user_id=current_user.id, score_value=score.score_value, date=score.date)
    db.add(new_score)
    db.commit()
    db.refresh(new_score)
    return new_score

@app.get("/api/scores", response_model=list[schemas.ScoreResponse])
def get_scores(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    scores = db.query(models.Score).filter(models.Score.user_id == current_user.id).order_by(desc(models.Score.date)).all()
    return scores

# --- CHARITIES --- #
@app.get("/api/charities", response_model=list[schemas.CharityResponse])
def list_charities(db: Session = Depends(get_db)):
    return db.query(models.Charity).all()

@app.post("/api/admin/charities", response_model=schemas.CharityResponse)
def add_charity(charity: schemas.CharityCreate, db: Session = Depends(get_db), admin: models.User = Depends(auth.get_current_admin)):
    db_charity = models.Charity(**charity.dict())
    db.add(db_charity)
    db.commit()
    db.refresh(db_charity)
    return db_charity

# --- DRAWS & ADMIN --- #
@app.post("/api/admin/draws", response_model=schemas.DrawResponse)
def create_draw(draw: schemas.DrawCreate, db: Session = Depends(get_db), admin: models.User = Depends(auth.get_current_admin)):
    new_draw = models.Draw(month=draw.month, prize_pool_total=1000.0) # Example predefined pool
    db.add(new_draw)
    db.commit()
    db.refresh(new_draw)
    return new_draw

@app.post("/api/admin/draws/{draw_id}/run")
def execute_draw(draw_id: int, use_algorithm: bool = False, db: Session = Depends(get_db), admin: models.User = Depends(auth.get_current_admin)):
    return draw_engine.run_draw(db, draw_id, use_algorithm)

@app.get("/api/draws", response_model=list[schemas.DrawResponse])
def list_draws(db: Session = Depends(get_db)):
    return db.query(models.Draw).filter(models.Draw.is_published == True).all()

# --- FRONTEND ROUTES --- #
@app.get("/")
def home_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/dashboard")
def dashboard_page(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/admin")
def admin_page(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})


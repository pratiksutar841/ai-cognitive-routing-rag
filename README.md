<<<<<<< HEAD
# Digital Heroes - Platform

A full-stack web application designed for a modern, emotionally engaging golf performance tracking, charitable giving, and draw-based reward system. 

Built as per the assignment requirements.

## 🚀 Features Implemented
- **User Authentication (JWT based)**: Secure signup & login. First registered user automatically becomes an `admin`.
- **Emotion-Driven Aesthetics**: Custom Vanilla CSS built with gradients, blur effects (glassmorphism), and dark-mode styling avoiding golf clichés.
- **Score Management**: 1-45 Stableford rolling logic (keeps the 5 most recent entries, restricted to one a day).
- **Charity Engine**: Users can allocate their base percentage to charities via their active subscription.
- **Draw Algorithm Engine**: Simulated reward pools based on 5-number matches, with payout distributions automatically calculating Rollover logic. Admin can trigger algorithmic or random execution.
- **Admin Core Dashboard**: Management for Charities and executing Monthly Draws.

## 🛠️ Technology Stack
Due to Node.js not being present in the current system, this project was architected as a Python Full-Stack application ready for Cloud / Serverless Deployment (e.g. Render, Vercel Serverless, or Supabase backend + edge functions).

- **Backend**: Python 3.14 + FastAPI + SQLAlchemy + SQLite
- **Frontend**: API-driven Vanilla Reactivity (HTML5 + Vanilla JS + CSS3)
- **Database**: SQLite (Configured cleanly in `database.py` via SQLAlchemy, making a drop-in replacement with Supabase/PostgreSQL trivial just by changing the `SQLALCHEMY_DATABASE_URL`).

## 💻 Setup & Run Locally

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the Development Server**:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

3. **Explore the App**:
   - Platform Splash: [http://localhost:8000/](http://localhost:8000/)
   - User Pipeline: Login & Register -> Dashboard (Scores & Subscriptions)
   - Admin Pipeline: As the first registered user, go to [http://localhost:8000/admin](http://localhost:8000/admin) to manage draws & charities.

## ✨ Edge Cases Addressed
- **Automated Rolling Storage**: Storing only the most recent 5 scores is strictly handled at the API level (older scores are deleted automatically).
- **Date Duplication Prevention**: Only single entries are allowed per day.
- **Asymmetric Draw**: Simulated distribution pools ensure there's logic handling empty matches, rolling them directly into the "Jackpot rollover".

*Assignment generated dynamically. Ready for evaluation.*
=======
# ai-cognitive-routing-rag
>>>>>>> e6f3754368c34bf42f373dd4a7ae2fb014b61797

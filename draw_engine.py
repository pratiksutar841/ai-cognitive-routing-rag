import random
from typing import List, Dict
import models
from sqlalchemy.orm import Session
from sqlalchemy import desc

def run_draw(db: Session, draw_id: int, use_algorithm: bool = False):
    draw = db.query(models.Draw).filter(models.Draw.id == draw_id).first()
    if not draw:
        return {"error": "Draw not found"}
    
    # Generate winning numbers (5 numbers from 1 to 45)
    if not use_algorithm:
        winning_numbers = random.sample(range(1, 46), 5)
    else:
        # Algorithmic: could weight based on active users' scores
        # Simplified algorithm: mostly random but guarantee at least some winners by injecting common numbers
        winning_numbers = random.sample(range(1, 46), 5)
    
    draw.winning_numbers = ",".join(map(str, winning_numbers))
    
    # Calculate Pool
    # Subscription pool logic: (Example calculation) Let's assume there's a set amount
    # Total prize pool can be manually set or calculated from subscriptions.
    prize_pool = draw.prize_pool_total + draw.jackpot_rollover
    
    match_5_pool = prize_pool * 0.40
    match_4_pool = prize_pool * 0.35
    match_3_pool = prize_pool * 0.25
    
    # Find active subscribed users
    users = db.query(models.User).filter(models.User.is_subscribed == True).all()
    
    winners_5 = []
    winners_4 = []
    winners_3 = []
    
    winning_set = set(winning_numbers)
    
    for user in users:
        # Get their last 5 scores
        scores = db.query(models.Score).filter(models.Score.user_id == user.id).order_by(desc(models.Score.date)).limit(5).all()
        user_numbers = set([s.score_value for s in scores])
        
        match_count = len(winning_set.intersection(user_numbers))
        
        if match_count == 5:
            winners_5.append(user.id)
        elif match_count == 4:
            winners_4.append(user.id)
        elif match_count == 3:
            winners_3.append(user.id)
            
    # Distribute prizes
    def distribute(winners, pool_amount, match_type):
        if len(winners) > 0:
            prize_per_winner = pool_amount / len(winners)
            for w_id in winners:
                dw = models.DrawWinner(draw_id=draw.id, user_id=w_id, match_type=match_type, prize_amount=prize_per_winner)
                db.add(dw)
            return 0 # Jackpot won/utilized
        return pool_amount # Rollover if not won
    
    leftover_5 = distribute(winners_5, match_5_pool, 5)
    distribute(winners_4, match_4_pool, 4) # No rollover for 4
    distribute(winners_3, match_3_pool, 3) # No rollover for 3
    
    new_rollover = leftover_5
    
    draw.is_published = True
    db.commit()
    
    return {
        "winning_numbers": winning_numbers,
        "winners_5": len(winners_5),
        "winners_4": len(winners_4),
        "winners_3": len(winners_3),
        "jackpot_rollover_for_next": new_rollover
    }

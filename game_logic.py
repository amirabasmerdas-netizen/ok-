import random
from datetime import datetime, timedelta
from database import Database

class GameLogic:
    def __init__(self, db):
        self.db = db
    
    def calculate_daily_resources(self, country_id):
        """محاسبه منابع روزانه برای یک کشور"""
        country = self.db.get_country_by_id(country_id)
        if not country:
            return None
        
        # شاخص‌های تولید
        base_production = {
            'gold': random.randint(10, 30),
            'iron': random.randint(10, 30),
            'stone': random.randint(10, 30),
            'food': random.randint(20, 50)
        }
        
        # اعمال بونس ویژه کشور
        special_resource = country[2]
        if special_resource == 'طلا':
            base_production['gold'] = int(base_production['gold'] * 1.5)
        elif special_resource == 'آهن':
            base_production['iron'] = int(base_production['iron'] * 1.5)
        elif special_resource == 'غذا':
            base_production['food'] = int(base_production['food'] * 1.5)
        elif special_resource == 'سنگ':
            base_production['stone'] = int(base_production['stone'] * 1.5)
        
        # اعمال هزینه ارتش
        army_size = country[5]
        base_production['food'] -= army_size * 0.1
        
        return base_production
    
    def ai_decision_making(self, ai_country_id):
        """تصمیم‌گیری هوش مصنوعی"""
        decisions = []
        
        # تصمیم‌های تصادفی AI
        actions = ['attack', 'defend', 'ally', 'resource_focus']
        chosen_action = random.choice(actions)
        
        if chosen_action == 'attack':
            # حمله به کشوری تصادفی
            all_countries = self.db.get_all_countries()
            target_country = random.choice([c for c in all_countries if c[0] != ai_country_id])
            
            decisions.append({
                'type': 'WAR',
                'target': target_country[0],
                'aggressiveness': random.randint(30, 90)
            })
        
        elif chosen_action == 'resource_focus':
            # تمرکز روی تولید منابع
            resources = ['gold', 'iron', 'stone', 'food']
            focus = random.choice(resources)
            
            decisions.append({
                'type': 'RESOURCE_FOCUS',
                'resource': focus,
                'boost': random.randint(10, 30)
            })
        
        return decisions
    
    def simulate_battle(self, attacker_id, defender_id):
        """شبیه‌سازی نبرد"""
        attacker = self.db.get_country_by_id(attacker_id)
        defender = self.db.get_country_by_id(defender_id)
        
        if not attacker or not defender:
            return None
        
        # قدرت ارتش
        attacker_power = attacker[5] * (attacker[7] / 100)  # ارتش × (آهن/100)
        defender_power = defender[5] * (defender[8] / 100)  # ارتش × (دفاع/100)
        
        # فاکتور شانس
        luck = random.uniform(0.8, 1.2)
        attacker_power *= luck
        
        if attacker_power > defender_power:
            # حمله موفق
            damage_ratio = (attacker_power - defender_power) / attacker_power
            
            # خسارات
            defender_loss = int(defender[5] * damage_ratio * 0.7)
            attacker_loss = int(attacker[5] * (1 - damage_ratio) * 0.3)
            
            # غنائم
            gold_loot = int(defender[6] * damage_ratio * 0.3)
            iron_loot = int(defender[7] * damage_ratio * 0.2)
            
            return {
                'winner': attacker_id,
                'loser': defender_id,
                'defender_loss': defender_loss,
                'attacker_loss': attacker_loss,
                'gold_loot': gold_loot,
                'iron_loot': iron_loot,
                'damage_ratio': damage_ratio
            }
        else:
            # دفاع موفق
            damage_ratio = (defender_power - attacker_power) / defender_power
            
            # خسارات
            attacker_loss = int(attacker[5] * damage_ratio * 0.5)
            defender_loss = int(defender[5] * (1 - damage_ratio) * 0.2)
            
            return {
                'winner': defender_id,
                'loser': attacker_id,
                'defender_loss': defender_loss,
                'attacker_loss': attacker_loss,
                'gold_loot': 0,
                'iron_loot': 0,
                'damage_ratio': damage_ratio
            }
    
    def check_season_winner(self, season_id):
        """بررسی برنده فصل"""
        countries = self.db.get_all_countries()
        
        # فقط بازیکنان انسانی می‌توانند برنده شوند
        human_countries = [c for c in countries if c[4] == 'HUMAN']
        
        if not human_countries:
            return None
        
        # امتیازبندی بر اساس منابع و قدرت نظامی
        scores = []
        for country in human_countries:
            score = (
                country[6] * 1.0 +  # طلا
                country[7] * 1.5 +  # آهن
                country[8] * 1.2 +  # سنگ
                country[9] * 0.8 +  # غذا
                country[5] * 2.0 +  # ارتش
                country[10] * 1.5    # دفاع
            )
            scores.append((country[0], score, country[12]))  # country_id, score, player_id
        
        # انتخاب برنده با بیشترین امتیاز
        scores.sort(key=lambda x: x[1], reverse=True)
        winner_country_id, winner_score, winner_player_id = scores[0]
        
        return {
            'country_id': winner_country_id,
            'player_id': winner_player_id,
            'score': winner_score
        }

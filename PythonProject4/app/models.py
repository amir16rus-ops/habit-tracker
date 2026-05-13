from datetime import datetime, date
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager

@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(256))
    avatar_path = db.Column(db.String(256), default='default_avatar.png')
    xp = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    habits = db.relationship('Habit', backref='owner', lazy='dynamic')
    achievements_unlocked = db.relationship('UserAchievement', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def add_xp(self, amount):
        self.xp += amount
        self.check_achievements()

    def get_level(self):
        return (self.xp // 100) + 1

    def get_progress_to_next_level(self):
        return self.xp % 100

    def check_achievements(self):
        all_achievements = Achievement.query.all()
        for ach in all_achievements:
            if not self.has_achievement(ach.id):
                if ach.required_xp and self.xp >= ach.required_xp:
                    self.unlock_achievement(ach.id)

    def has_achievement(self, ach_id):
        return UserAchievement.query.filter_by(user_id=self.id, achievement_id=ach_id).first() is not None

    def unlock_achievement(self, ach_id):
        new_ach = UserAchievement(user_id=self.id, achievement_id=ach_id)
        db.session.add(new_ach)

    def __repr__(self):
        return f'<User {self.username}>'

class Habit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200))
    category = db.Column(db.String(50), default='General')
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    logs = db.relationship('HabitLog', backref='habit', lazy='dynamic', cascade='all, delete-orphan')

    def get_streak(self):
        logs = self.logs.order_by(HabitLog.date.desc()).all()
        streak = 0
        today = date.today()
        for log in logs:
            if log.completed:
                if log.date == today or (streak == 0 and log.date == today.replace(day=today.day-1)):
                    streak += 1
                elif log.date < today.replace(day=today.day - streak):
                    break
            else:
                break
        return streak

    def __repr__(self):
        return f'<Habit {self.title}>'

class HabitLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    habit_id = db.Column(db.Integer, db.ForeignKey('habit.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    completed = db.Column(db.Boolean, default=False)
    __table_args__ = (db.UniqueConstraint('habit_id', 'date', name='_habit_date_uc'),)

class Achievement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), unique=True)
    description = db.Column(db.String(255))
    icon_name = db.Column(db.String(50), default='trophy')
    required_xp = db.Column(db.Integer)

class UserAchievement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    achievement_id = db.Column(db.Integer, db.ForeignKey('achievement.id'))
    unlocked_at = db.Column(db.DateTime, default=datetime.utcnow)

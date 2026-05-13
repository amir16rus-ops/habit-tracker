from flask import jsonify, Blueprint
from flask_login import current_user, login_required
from app.models import Habit, HabitLog
from datetime import date

bp = Blueprint('api', __name__)

@bp.route('/habits', methods=['GET'])
@login_required
def get_habits():
    habits = current_user.habits.all()
    output = []
    for habit in habits:
        habit_data = {
            'id': habit.id,
            'title': habit.title,
            'category': habit.category,
            'created_at': habit.created_at.strftime('%Y-%m-%d'),
            'streak': habit.get_streak()
        }
        output.append(habit_data)
    return jsonify({'habits': output})

@bp.route('/stats', methods=['GET'])
@login_required
def get_user_stats():
    total_habits = current_user.habits.count()
    completed_today = HabitLog.query.join(Habit).filter(
        Habit.user_id == current_user.id,
        HabitLog.date == date.today(),
        HabitLog.completed == True
    ).count()
    return jsonify({
        'username': current_user.username,
        'level': current_user.get_level(),
        'xp': current_user.xp,
        'total_habits': total_habits,
        'completed_today': completed_today
    })
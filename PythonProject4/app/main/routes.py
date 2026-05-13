from flask import render_template, redirect, url_for, flash, request, Blueprint, jsonify
from flask_login import current_user, login_required
from app import db
from app.models import Habit, HabitLog
from app.forms import HabitForm
from app.utils import get_motivational_quote, calculate_habit_stats
from datetime import date
from config import Config

bp = Blueprint('main', __name__)

@bp.route('/')
@bp.route('/index')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    quote = get_motivational_quote()
    return render_template('index.html', title='Главная', quote=quote)

@bp.route('/dashboard')
@login_required
def dashboard():
    habits = current_user.habits.all()
    stats_list = []
    for habit in habits:
        stats = calculate_habit_stats(habit)
        stats_list.append({"habit": habit, "stats": stats})
    quote = get_motivational_quote()
    return render_template('dashboard.html', title='Мои привычки', stats_list=stats_list, quote=quote)

@bp.route('/habit/new', methods=['GET', 'POST'])
@login_required
def new_habit():
    form = HabitForm()
    if form.validate_on_submit():
        habit = Habit(
            title=form.title.data,
            description=form.description.data,
            category=form.category.data,
            owner=current_user._get_current_object()
        )
        db.session.add(habit)
        db.session.commit()
        flash('Привычка создана!', 'success')
        return redirect(url_for('main.dashboard'))
    return render_template('create_habit.html', title='Новая привычка', form=form)

@bp.route('/habit/<int:id>/toggle', methods=['POST'])
@login_required
def toggle_habit(id):
    habit = Habit.query.get_or_404(id)
    if habit.owner != current_user:
        return jsonify({"error": "Unauthorized"}), 403
    today = date.today()
    log = HabitLog.query.filter_by(habit_id=id, date=today).first()
    if log:
        log.completed = not log.completed
    else:
        log = HabitLog(habit_id=id, date=today, completed=True)
        db.session.add(log)
        if log.completed:
            current_user.add_xp(Config.XP_PER_HABIT)
            flash(f"+{Config.XP_PER_HABIT} XP!", 'success')
    db.session.commit()
    return redirect(url_for('main.dashboard'))

@bp.route('/habit/<int:id>/delete', methods=['POST'])
@login_required
def delete_habit(id):
    habit = Habit.query.get_or_404(id)
    if habit.owner != current_user:
        return jsonify({"error": "Unauthorized"}), 403
    db.session.delete(habit)
    db.session.commit()
    flash('Привычка удалена.', 'warning')
    return redirect(url_for('main.dashboard'))
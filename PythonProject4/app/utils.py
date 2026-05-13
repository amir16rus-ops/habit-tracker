import os
import uuid
from PIL import Image
from flask import current_app
import requests
from datetime import date

def save_picture(form_picture, old_filename=None):
    random_hex = uuid.uuid4().hex
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext
    picture_path = os.path.join(current_app.root_path, 'static/uploads', picture_fn)
    output_size = (125, 125)
    i = Image.open(form_picture)
    i.thumbnail(output_size)
    i.save(picture_path)
    if old_filename and old_filename != 'default_avatar.png':
        old_path = os.path.join(current_app.root_path, 'static/uploads', old_filename)
        if os.path.exists(old_path):
            os.remove(old_path)
    return picture_fn

def get_motivational_quote():
    try:
        response = requests.get("https://api.quotable.io/random", timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {"content": data.get('content', 'Будь лучше, чем вчера.'), "author": data.get('author', 'Неизвестный')}
    except Exception:
        pass
    fallback_quotes = [
        {"content": "Маленькие шаги ведут к большим целям.", "author": "Народная мудрость"},
        {"content": "Дисциплина — это решение делать то, чего очень не хочется делать, чтобы достичь того, чего очень хочется достичь.", "author": "Джон Максвелл"}
    ]
    import random
    return random.choice(fallback_quotes)

def calculate_habit_stats(habit):
    logs = habit.logs.all()
    total_completed = logs.filter_by(completed=True).count()
    streak = 0
    today = date.today()
    sorted_logs = sorted(logs, key=lambda x: x.date, reverse=True)
    for log in sorted_logs:
        if log.completed:
            if log.date == today or (streak == 0 and log.date == today.replace(day=today.day-1)):
                streak += 1
            elif log.date < today.replace(day=today.day - streak):
                break
        else:
            break
    return {"total": total_completed, "streak": streak}
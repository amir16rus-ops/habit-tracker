from app import create_app, db
from app.models import User, Habit, Achievement

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Habit': Habit}

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not Achievement.query.first():
            ach1 = Achievement(title="Новичок", description="Наберите 100 XP", required_xp=100)
            ach2 = Achievement(title="Мастер", description="Наберите 500 XP", required_xp=500)
            db.session.add_all([ach1, ach2])
            db.session.commit()
    app.run(debug=True)
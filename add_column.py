from app import app, db

with app.app_context():
    try:
        with db.engine.connect() as conn:
            conn.execute(db.text('ALTER TABLE chat_room ADD COLUMN icon_color VARCHAR(7) DEFAULT "#3b82f6"'))
            conn.commit()
        print('Column icon_color added successfully to chat_room table')
    except Exception as e:
        print(f'Error adding column: {e}')

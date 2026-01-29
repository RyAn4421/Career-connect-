from app import app, db

with app.app_context():
    try:
        with db.engine.connect() as conn:
            # Add blockchain_tx_hash column
            conn.execute(db.text('ALTER TABLE certificate ADD COLUMN blockchain_tx_hash VARCHAR(100)'))
            # Add blockchain_cert_hash column
            conn.execute(db.text('ALTER TABLE certificate ADD COLUMN blockchain_cert_hash VARCHAR(200)'))
            # Add blockchain_stored column
            conn.execute(db.text('ALTER TABLE certificate ADD COLUMN blockchain_stored BOOLEAN DEFAULT FALSE'))
            conn.commit()
        print('Blockchain columns added successfully to certificate table')
    except Exception as e:
        print(f'Error adding columns: {e}')

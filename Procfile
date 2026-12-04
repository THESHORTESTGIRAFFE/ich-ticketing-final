web: python -c "from app import create_db_and_seed; create_db_and_seed()" && gunicorn -w 4 -b 0.0.0.0:$PORT app:app

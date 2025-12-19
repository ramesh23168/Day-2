from sqlalchemy import create_engine
DATABASE_URL = "postgresql+psycopg2://postgres:Ramesh@localhost:5434/test_db"


engine = create_engine(DATABASE_URL)
def test_connection():
    try:
        # Try connecting
        with engine.connect() as conn:
            print("Database connection successful!")
    except Exception as e:
        print("Database connection failed:", e)

# Run test
if __name__ == "__main__":
    test_connection()
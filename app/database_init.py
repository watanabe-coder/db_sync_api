import os
import sys
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Add the parent directory to the path so we can import our models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import models, security
from app.database import Base, engine, SessionLocal
from app.schemas import UserCreate

def init_db():
    """Initialize the database by creating all tables and the first superuser."""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create a session
    db = SessionLocal()
    
    try:
        # Check if there are any users in the database
        user_count = db.query(models.User).count()
        
        if user_count == 0:
            # Create the first superuser
            load_dotenv()
            
            user_data = UserCreate(
                username=os.getenv("FIRST_SUPERUSER"),
                email=os.getenv("FIRST_SUPERUSER_EMAIL"),
                password=os.getenv("FIRST_SUPERUSER_PASSWORD"),
                is_superuser=True
            )
            
            # Hash the password
            hashed_password = security.get_password_hash(user_data.password)
            
            # Create the user
            db_user = models.User(
                username=user_data.username,
                email=user_data.email,
                hashed_password=hashed_password,
                is_superuser=True,
                is_active=True
            )
            
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            print(f"Created first superuser: {db_user.username}")
        else:
            print("Database already initialized with users.")
            
    except Exception as e:
        print(f"Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Database initialization complete.")

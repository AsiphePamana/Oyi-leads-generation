from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Render compatibility: Convert postgres:// to postgresql://
# Render provides postgres:// but SQLAlchemy requires postgresql://
database_url = settings.DATABASE_URL
if database_url and database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

# Create engine with connection pooling for production reliability
engine = create_engine(
    database_url,
    pool_size=5,          # Maximum number of connections to keep in pool
    max_overflow=10,      # Allow 10 extra connections if pool is full
    pool_pre_ping=True,   # Test connections before using them
    pool_recycle=3600     # Recycle connections after 1 hour
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

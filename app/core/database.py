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
# Increased for 20+ concurrent users
engine = create_engine(
    database_url,
    pool_size=20,         # 20 persistent connections (supports 20+ concurrent users)
    max_overflow=30,      # Allow 30 extra connections if pool is full (up to 50 total)
    pool_timeout=30,      # Wait up to 30 seconds for available connection
    pool_pre_ping=True,   # Test connections before using them
    pool_recycle=3600,    # Recycle connections after 1 hour
    echo_pool=False       # Set to True for debugging pool issues
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

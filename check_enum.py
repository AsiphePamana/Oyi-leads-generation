from app.core.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    result = conn.execute(text("SELECT unnest(enum_range(NULL::invitationtype))"))
    print('Enum values:', [row[0] for row in result])

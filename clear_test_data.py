from app.core.database import engine
from sqlalchemy import text

with engine.begin() as conn:
    result = conn.execute(text("DELETE FROM leads WHERE created_at >= NOW() - INTERVAL '1 hour'"))
    print(f"✅ Test data cleared ({result.rowcount} rows deleted)")

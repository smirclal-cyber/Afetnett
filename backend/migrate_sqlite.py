from dotenv import load_dotenv
load_dotenv()
from app.db import engine, Base
from sqlalchemy import inspect, text
if engine.dialect.name != 'sqlite':
    raise SystemExit('SQLite dışındaki veritabanları için ekip migration hazırlamalıdır.')
Base.metadata.create_all(engine)
with engine.begin() as conn:
    if 'disaster_id' not in {c['name'] for c in inspect(conn).get_columns('reports')}:
        conn.execute(text('ALTER TABLE reports ADD COLUMN disaster_id INTEGER REFERENCES disasters(id) ON DELETE SET NULL'))
print('SQLite şeması hazır.')

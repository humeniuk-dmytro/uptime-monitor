import os

# app.config requires a DSN at import time; unit tests never open a connection
os.environ.setdefault("DATABASE_URL", "mysql+aiomysql://test:test@localhost:3306/test")



from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-44bf5b7e3c754faa9ba6364ef847ff80-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE2NTM2NjksInAiOnsicm9hIjp7Im5zIjpbIjAxOWVkMmQ1LTdlMDEtNzU2My05MDQzLWNjZDI0NTdmNDc5MCJdfSwicnciOnsibnMiOlsiMDE5ZWQyZDUtN2UwMS03NTYzLTkwNDMtY2NkMjQ1N2Y0NzkwIl19fSwicmlkIjoiMTQ3ODdhYjUtZTEwMy00OGUyLWFkYjMtN2MxYWQ0NjQwYTkyIn0.zjM4bfFG6tlQAZwfWNZpzUg1qlFwwq1O6ANRwt6bp2L7J6w_ZmuycA90ons_9Y9JXG66CZxAvnfq5V3tEYi3CQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()


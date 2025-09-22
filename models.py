from sqlalchemy import Column, Integer, String, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

Base = declarative_base()

class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    priority = Column(String, default="Medium")
    assigned_to = Column(String, default="Unassigned")
    status = Column(String, default="Open")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

# Database setup
engine = create_engine("sqlite:///tickets.db", connect_args={"check_same_thread": False})

# ✅ This line creates the tickets table and the database file if it doesn't exist
Base.metadata.create_all(engine)

SessionLocal = sessionmaker(bind=engine)

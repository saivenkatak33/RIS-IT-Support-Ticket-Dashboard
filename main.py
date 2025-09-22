# main.py
from fastapi import FastAPI, Request, Form, Depends, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import Column, Integer, String, DateTime, create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from collections import Counter
from datetime import datetime

# ----------------------------
# Database setup
# ----------------------------
DATABASE_URL = "sqlite:///./tickets.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ----------------------------
# Ticket model
# ----------------------------
class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    priority = Column(String, default="Medium")
    status = Column(String, default="Open")
    assigned_to = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

# Create tables
Base.metadata.create_all(bind=engine)

# ----------------------------
# FastAPI app setup
# ----------------------------
app = FastAPI()
templates = Jinja2Templates(directory="templates")

# ----------------------------
# Dashboard route
# ----------------------------
@app.get("/", response_class=HTMLResponse)
def dashboard(
    request: Request,
    status: str = Query(None),
    priority: str = Query(None),
    assigned_to: str = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Ticket)
    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)
    if assigned_to:
        query = query.filter(Ticket.assigned_to == assigned_to)

    tickets = query.all()
    open_count = db.query(Ticket).filter(Ticket.status=="Open").count()
    closed_count = db.query(Ticket).filter(Ticket.status=="Closed").count()

    status_counts = Counter([t.status for t in tickets])
    priority_counts = Counter([t.priority for t in tickets])

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "tickets": tickets,
        "open_count": open_count,
        "closed_count": closed_count,
        "status_counts": status_counts,
        "priority_counts": priority_counts,
        "status_filter": status or "",
        "priority_filter": priority or "",
        "assigned_filter": assigned_to or ""
    })

# ----------------------------
# Add ticket route
# ----------------------------
@app.post("/add_ticket")
def add_ticket(
    title: str = Form(...),
    description: str = Form(...),
    priority: str = Form(...),
    db: Session = Depends(get_db)
):
    new_ticket = Ticket(
        title=title,
        description=description,
        priority=priority,
        status="Open",
        assigned_to=None
    )
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)
    return RedirectResponse("/", status_code=303)

# ----------------------------
# Update ticket route
# ----------------------------
@app.post("/update_ticket")
def update_ticket(
    ticket_id: int = Form(...),
    status: str = Form(...),
    assigned_to: str = Form(...),
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if ticket:
        ticket.status = status
        ticket.assigned_to = assigned_to
        db.commit()
    return RedirectResponse("/", status_code=303)

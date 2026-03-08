from fastapi import FastAPI

from app.database import Base, engine
from app.routes import auth, tasks, habits

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Task & Habit Tracker API",
    description=(
        "A RESTful API for managing personal tasks and habits. "
        "Supports user authentication via JWT, full CRUD operations on tasks "
        "and habits, daily habit tracking with streaks, filtering, and pagination."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(habits.router)


@app.get("/", tags=["Root"])
def root():
    """Health-check / welcome endpoint."""
    return {
        "message": "Task & Habit Tracker API",
        "docs": "/docs",
        "version": "1.0.0",
    }

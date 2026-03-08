import math
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.habit import Habit, HabitLog, HabitFrequency
from app.models.user import User
from app.schemas.habit import (
    HabitCreate,
    HabitUpdate,
    HabitResponse,
    HabitListResponse,
    HabitLogCreate,
    HabitLogResponse,
)
from app.auth.dependencies import get_current_user

router = APIRouter(prefix="/habits", tags=["Habits"])


def _compute_streak(habit: Habit) -> int:
    """Compute the current consecutive-day streak for a habit."""
    if not habit.logs:
        return 0

    sorted_dates = sorted({log.completed_date for log in habit.logs}, reverse=True)
    if not sorted_dates:
        return 0

    today = date.today()
    if sorted_dates[0] < today - timedelta(days=1):
        return 0

    streak = 1
    for i in range(1, len(sorted_dates)):
        if sorted_dates[i - 1] - sorted_dates[i] == timedelta(days=1):
            streak += 1
        else:
            break
    return streak


def _habit_to_response(habit: Habit) -> HabitResponse:
    return HabitResponse(
        id=habit.id,
        name=habit.name,
        description=habit.description,
        frequency=habit.frequency,
        category=habit.category,
        target_count=habit.target_count,
        is_active=habit.is_active,
        created_at=habit.created_at,
        updated_at=habit.updated_at,
        owner_id=habit.owner_id,
        current_streak=_compute_streak(habit),
        logs=habit.logs,
    )


@router.post("/", response_model=HabitResponse, status_code=status.HTTP_201_CREATED)
def create_habit(
    habit_data: HabitCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new habit for the authenticated user."""
    habit = Habit(**habit_data.model_dump(), owner_id=current_user.id)
    db.add(habit)
    db.commit()
    db.refresh(habit)
    return _habit_to_response(habit)


@router.get("/", response_model=HabitListResponse)
def list_habits(
    frequency: HabitFrequency | None = Query(None, description="Filter by frequency"),
    category: str | None = Query(None, description="Filter by category"),
    is_active: bool | None = Query(None, description="Filter by active status"),
    search: str | None = Query(None, description="Search in name and description"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List habits for the authenticated user with optional filters and pagination."""
    query = db.query(Habit).filter(Habit.owner_id == current_user.id)

    if frequency is not None:
        query = query.filter(Habit.frequency == frequency)
    if category is not None:
        query = query.filter(Habit.category == category)
    if is_active is not None:
        query = query.filter(Habit.is_active == is_active)
    if search is not None:
        search_term = f"%{search}%"
        query = query.filter(Habit.name.ilike(search_term) | Habit.description.ilike(search_term))

    total = query.count()
    pages = math.ceil(total / per_page) if total > 0 else 1
    habits = query.order_by(Habit.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()

    return HabitListResponse(
        habits=[_habit_to_response(h) for h in habits],
        total=total,
        page=page,
        per_page=per_page,
        pages=pages,
    )


@router.get("/{habit_id}", response_model=HabitResponse)
def get_habit(
    habit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific habit by ID, including completion logs and current streak."""
    habit = db.query(Habit).filter(Habit.id == habit_id, Habit.owner_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found")
    return _habit_to_response(habit)


@router.put("/{habit_id}", response_model=HabitResponse)
def update_habit(
    habit_id: int,
    habit_data: HabitUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a habit."""
    habit = db.query(Habit).filter(Habit.id == habit_id, Habit.owner_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found")

    for field, value in habit_data.model_dump(exclude_unset=True).items():
        setattr(habit, field, value)

    db.commit()
    db.refresh(habit)
    return _habit_to_response(habit)


@router.delete("/{habit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_habit(
    habit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a habit and all its logs."""
    habit = db.query(Habit).filter(Habit.id == habit_id, Habit.owner_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found")

    db.delete(habit)
    db.commit()


@router.post("/{habit_id}/log", response_model=HabitLogResponse, status_code=status.HTTP_201_CREATED)
def log_habit_completion(
    habit_id: int,
    log_data: HabitLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Log a habit completion for a given day. If already logged for that day, updates the count."""
    habit = db.query(Habit).filter(Habit.id == habit_id, Habit.owner_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found")

    existing = (
        db.query(HabitLog)
        .filter(HabitLog.habit_id == habit_id, HabitLog.completed_date == log_data.completed_date)
        .first()
    )
    if existing:
        existing.count += log_data.count
        if log_data.note:
            existing.note = log_data.note
        db.commit()
        db.refresh(existing)
        return existing

    log_entry = HabitLog(**log_data.model_dump(), habit_id=habit_id)
    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return log_entry


@router.get("/{habit_id}/logs", response_model=list[HabitLogResponse])
def get_habit_logs(
    habit_id: int,
    start_date: date | None = Query(None, description="Filter logs from this date"),
    end_date: date | None = Query(None, description="Filter logs until this date"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get completion logs for a habit, optionally filtered by date range."""
    habit = db.query(Habit).filter(Habit.id == habit_id, Habit.owner_id == current_user.id).first()
    if not habit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found")

    query = db.query(HabitLog).filter(HabitLog.habit_id == habit_id)
    if start_date:
        query = query.filter(HabitLog.completed_date >= start_date)
    if end_date:
        query = query.filter(HabitLog.completed_date <= end_date)

    return query.order_by(HabitLog.completed_date.desc()).all()

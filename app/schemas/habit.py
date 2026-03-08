from datetime import datetime, date

from pydantic import BaseModel, Field

from app.models.habit import HabitFrequency


class HabitLogCreate(BaseModel):
    completed_date: date = Field(default_factory=date.today)
    count: int = Field(1, ge=1)
    note: str | None = None


class HabitLogResponse(BaseModel):
    id: int
    completed_date: date
    count: int
    note: str | None
    created_at: datetime
    habit_id: int

    model_config = {"from_attributes": True}


class HabitCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    frequency: HabitFrequency = HabitFrequency.DAILY
    category: str | None = Field(None, max_length=100)
    target_count: int = Field(1, ge=1)


class HabitUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = None
    frequency: HabitFrequency | None = None
    category: str | None = Field(None, max_length=100)
    target_count: int | None = Field(None, ge=1)
    is_active: bool | None = None


class HabitResponse(BaseModel):
    id: int
    name: str
    description: str | None
    frequency: HabitFrequency
    category: str | None
    target_count: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    owner_id: int
    current_streak: int = 0
    logs: list[HabitLogResponse] = []

    model_config = {"from_attributes": True}


class HabitListResponse(BaseModel):
    habits: list[HabitResponse]
    total: int
    page: int
    per_page: int
    pages: int

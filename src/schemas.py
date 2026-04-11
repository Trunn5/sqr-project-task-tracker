"""Pydantic schemas for task API payloads."""

from pydantic import BaseModel, ConfigDict


class TaskBase(BaseModel):
    """Shared fields for task representations."""

    title: str
    description: str | None = None
    status: str
    priority: str


class TaskCreate(TaskBase):
    """Payload for creating a task."""

    pass


class TaskUpdate(BaseModel):
    """Partial update payload; all fields optional."""

    title: str | None = None
    description: str | None = None
    status: str | None = None
    priority: str | None = None


class TaskResponse(TaskBase):
    """Task as returned from the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int

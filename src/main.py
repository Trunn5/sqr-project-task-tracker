from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from . import models
from .schemas import TaskCreate, TaskResponse, TaskUpdate


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Task Tracker API",
    description="Task and issue tracker API",
    version="0.1.0",
    lifespan=lifespan,
)


def _task_or_404(db: Session, task_id: int) -> models.Task:
    row = db.get(models.Task, task_id)
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return row


@app.post(
    "/tasks/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    body: TaskCreate,
    db: Session = Depends(get_db),
) -> TaskResponse:
    row = models.Task(
        title=body.title,
        description=body.description,
        status=body.status,
        priority=body.priority,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return TaskResponse.model_validate(row)


@app.get("/tasks/", response_model=list[TaskResponse])
def list_tasks(db: Session = Depends(get_db)) -> list[TaskResponse]:
    rows = db.scalars(select(models.Task)).all()
    return [TaskResponse.model_validate(r) for r in rows]


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def read_task(
    task_id: int,
    db: Session = Depends(get_db),
) -> TaskResponse:
    row = _task_or_404(db, task_id)
    return TaskResponse.model_validate(row)


def _apply_fields(row: models.Task, body: TaskUpdate) -> None:
    for key, val in body.model_dump(exclude_unset=True).items():
        setattr(row, key, val)


@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    body: TaskUpdate,
    db: Session = Depends(get_db),
) -> TaskResponse:
    row = _task_or_404(db, task_id)
    _apply_fields(row, body)
    db.commit()
    db.refresh(row)
    return TaskResponse.model_validate(row)


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
) -> None:
    row = _task_or_404(db, task_id)
    db.delete(row)
    db.commit()

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.repositories.task_repo import TaskRepository
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate
from app.services.task_service import TaskService, DuplicateTaskError, TaskNotFoundError

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def get_task_service(db: Session = Depends(get_db)) -> TaskService:
    repo = TaskRepository(db=db)
    return TaskService(repo=repo)


@router.get("/", response_model=list[TaskResponse])
def get_tasks(service: TaskService = Depends(get_task_service)) -> list[TaskResponse]:
    return service.list_tasks()

@router.post("/" ,response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
        payload: TaskCreate,
        service: TaskService = Depends(get_task_service)
) -> TaskResponse:
    try:
        return service.create_task(payload.title)
    except DuplicateTaskError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
        task_id: int,
        payload: TaskUpdate,
        service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    try:
        return service.update_task(task_id, payload)
    except TaskNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc)
        ) from exc
    except DuplicateTaskError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc

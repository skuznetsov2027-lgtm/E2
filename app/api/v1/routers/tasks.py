import uuid
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db
from app.models.domain import Task, TaskPriority, TaskStatus
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("", response_model=list[TaskRead], summary="Отримати список завдань")
async def list_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    project_id: uuid.UUID | None = Query(None),
    status: TaskStatus | None = Query(None),
    priority: TaskPriority | None = Query(None),
    assignee_id: uuid.UUID | None = Query(None),
    sort_by: Literal["position", "priority", "due_date", "created_at", "title"] = Query("position"),
    order: Literal["asc", "desc"] = Query("asc"),
    db: AsyncSession = Depends(get_db),
) -> list[Task]:
    service = TaskService(db)
    return await service.get_tasks(
        skip, limit, project_id, status, priority, assignee_id, sort_by, order
    )


@router.post(
    "/{task_id}/attachment",
    summary="Завантажити вкладення до завдання",
    description="Приймає файли (PNG, JPEG, PDF, TXT) розміром до 5 МБ та прив'язує їх до завдання.",
    responses={
        404: {"description": "Завдання не знайдено"},
        413: {"description": "Файл занадто великий"},
        415: {"description": "Недозволений формат файлу"},
    },
)
async def upload_task_attachment(
    task_id: uuid.UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str | None]:
    service = TaskService(db)
    task = await service.attach_file_to_task(task_id, file)
    return {"filename": file.filename, "path": task.attachment_path}


@router.get(
    "/{task_id}/attachment",
    summary="Завантажити/отримати файл завдання",
    description="Повертає прикріплений до завдання файл клієнту.",
    response_class=FileResponse,
    responses={
        404: {"description": "Завдання або файл не знайдено"},
    },
)
async def download_task_attachment(
    task_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> FileResponse:
    service = TaskService(db)
    task = await service.get_task(task_id)
    if not task.attachment_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="До цього завдання не прикріплено файл",
        )

    file_path = Path(task.attachment_path)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Файл не знайдено на сервері",
        )

    return FileResponse(path=file_path, filename=file_path.name)


@router.get("/{task_id}", response_model=TaskRead, summary="Отримати завдання за ID")
async def get_task(task_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> Task:
    service = TaskService(db)
    return await service.get_task(task_id)


@router.post(
    "",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    summary="Створити нове завдання",
)
async def create_task(data: TaskCreate, db: AsyncSession = Depends(get_db)) -> Task:
    service = TaskService(db)
    return await service.create_task(data)


@router.patch("/{task_id}", response_model=TaskRead, summary="Оновити завдання")
async def update_task(
    task_id: uuid.UUID, data: TaskUpdate, db: AsyncSession = Depends(get_db)
) -> Task:
    service = TaskService(db)
    return await service.update_task(task_id, data)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Видалити завдання",
)
async def delete_task(task_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> None:
    service = TaskService(db)
    await service.delete_task(task_id)
import uuid

from sqlalchemy import asc, desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.domain import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 10,
        search: str | None = None,
        owner_id: uuid.UUID | None = None,
        sort_by: str = "created_at",
        order: str = "desc",
    ) -> list[Project]:
        # Вирішення проблеми N+1 через eager loading
        stmt = select(Project).options(selectinload(Project.tasks))

        # Фільтрація
        if search:
            stmt = stmt.where(Project.name.ilike(f"%{search}%"))
        if owner_id:
            stmt = stmt.where(Project.owner_id == owner_id)

        # Сортування
        allowed_sort = {
            "name": Project.name,
            "created_at": Project.created_at,
        }
        sort_col = allowed_sort.get(sort_by, Project.created_at)
        stmt = stmt.order_by(desc(sort_col) if order == "desc" else asc(sort_col))

        # Пагінація
        stmt = stmt.offset(skip).limit(limit)

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, project_id: uuid.UUID) -> Project | None:
        stmt = (
            select(Project)
            .options(selectinload(Project.tasks))
            .where(Project.id == project_id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: ProjectCreate) -> Project:
        project = Project(**data.model_dump())
        self.db.add(project)
        await self.db.commit()
        # Повертаємо через get_by_id, щоб підвантажився порожній список tasks
        # без помилки MissingGreenlet в async
        return await self.get_by_id(project.id)  # type: ignore

    async def update(self, project: Project, data: ProjectUpdate) -> Project:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(project, field, value)
        await self.db.commit()
        return await self.get_by_id(project.id)  # type: ignore

    async def delete(self, project: Project) -> None:
        await self.db.delete(project)
        await self.db.commit()
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task


class TaskRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def get_all(self) -> list[Task]:
        stmt = select(Task).order_by(Task.id)
        return list(self._db.scalars(stmt).all())

    def get_by_id(self, task_id: int) -> Task:
        stmt = select(Task).where(Task.id == task_id)
        return self._db.scalar(stmt)

    def get_by_title_ci(self, title: str) -> Task | None:
        stmt = select(Task).where(Task.title.ilike(title))
        return self._db.scalar(stmt)

    def add(self, title: str) -> Task:
        task = Task(title=title, completed=False)
        self._db.add(task)
        self._db.commit()
        self._db.refresh(task)
        return task

    def update(
            self,
            task: Task,
            *,
            title: str | None = None,
            completed: bool | None = None,
    ) -> Task:
        if title is not None:
            task.title = title
        if completed is not None:
            task.completed = completed

        self._db.commit()
        self._db.refresh(task)
        return task

from app.models.task import Task
from app.repositories.task_repo import TaskRepository
from app.schemas.task import TaskUpdate


class DuplicateTaskError(ValueError):
    """when a dublicate name of a task is found"""


class TaskNotFoundError(LookupError):
    """when looking for a tas; and no resault"""

class TaskService:
    def __init__(self, repo: TaskRepository) -> None:
        self._repo = repo

    def list_tasks(self)-> list[Task]:
        return self._repo.get_all()

    def create_task(self, title: str)-> Task:
        cleaned = title.strip()
        if not cleaned:
            raise ValueError("title can't be empty")

        if self._repo.get_by_title_ci(cleaned) is not None:
            raise DuplicateTaskError("there is another task with the same title")

        return self._repo.add(cleaned)

    def update_task(self, task_id: int, data: TaskUpdate) -> Task:
        task = self._repo.get_by_id(task_id)
        if task is None:
            raise TaskNotFoundError(f"there is no task with the id {task_id}")

        new_title: str | None = None
        if data.title is not None:
            cleaned = data.title.strip()
            if not cleaned:
                raise ValueError("title can't be empty")

            existing = self._repo.get_by_title_ci(cleaned)
            if existing is not None and existing.id != task_id:
                raise DuplicateTaskError("there is another task with the same title")

            new_title = cleaned

        return self._repo.update(
            task,
            title=new_title,
            completed=data.completed,
        )

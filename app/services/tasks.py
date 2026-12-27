"""Capa de negocio: reglas de la aplicación, sin saber nada de HTTP ni SQL."""

from collections.abc import Sequence

from app.models.task import Task
from app.repositories.tasks import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate


class TaskNotFoundError(Exception):
    def __init__(self, task_id: int) -> None:
        super().__init__(f"No existe la tarea {task_id}")


class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    def list(self) -> Sequence[Task]:
        return self.repository.list()

    def get(self, task_id: int) -> Task:
        task = self.repository.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    def create(self, data: TaskCreate) -> Task:
        return self.repository.save(Task(title=data.title))

    def update(self, task_id: int, data: TaskUpdate) -> Task:
        task = self.get(task_id)
        task.title = data.title
        task.done = data.done
        return self.repository.save(task)

    def delete(self, task_id: int) -> None:
        self.repository.delete(self.get(task_id))

"""Capa HTTP: recibe la petición, llama al servicio y devuelve la respuesta."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.repositories.tasks import TaskRepository
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.tasks import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_service(session: Annotated[Session, Depends(get_session)]) -> TaskService:
    return TaskService(TaskRepository(session))


Service = Annotated[TaskService, Depends(get_service)]


@router.get("", response_model=list[TaskRead])
def list_tasks(service: Service):
    return service.list()


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: int, service: Service):
    return service.get(task_id)


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, service: Service):
    return service.create(data)


@router.put("/{task_id}", response_model=TaskRead)
def update_task(task_id: int, data: TaskUpdate, service: Service):
    return service.update(task_id, data)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, service: Service) -> None:
    service.delete(task_id)

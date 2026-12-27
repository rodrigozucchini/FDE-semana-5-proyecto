from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routers.tasks import router
from app.services.tasks import TaskNotFoundError

# Las tablas las crean las migraciones: uv run alembic upgrade head
app = FastAPI(title="API de tareas")
app.include_router(router)


@app.exception_handler(TaskNotFoundError)
def task_not_found(request: Request, exc: TaskNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})

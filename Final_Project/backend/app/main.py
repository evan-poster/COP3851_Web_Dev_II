from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from tortoise.contrib.fastapi import register_tortoise
from app.database import init_db, close_db
from app.models import User, Task, User_Pydantic, UserIn_Pydantic, Task_Pydantic, TaskIn_Pydantic
from app.auth import authenticate_user, get_current_user, get_password_hash, create_access_token
from app.config import DATABASE_URL
from pydantic import BaseModel

app = FastAPI(title="Laser Tasks API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

register_tortoise(
    app,
    db_url=DATABASE_URL,
    modules={"models": ["app.models"]},
    generate_schemas=True,
    add_exception_handlers=True,
)


@app.on_event("startup")
async def startup_event():
    await init_db()


@app.on_event("shutdown")
async def shutdown_event():
    await close_db()


@app.post("/register", response_model=User_Pydantic)
async def register(user: UserIn_Pydantic):
    user_obj = await User.create(username=user.username, password_hash=get_password_hash(user.password_hash))
    return await User_Pydantic.from_tortoise_orm(user_obj)


class LoginRequest(BaseModel):
    username: str
    password: str

@app.post("/login")
async def login(request: LoginRequest):
    user = await authenticate_user(request.username, request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/tasks", response_model=list[Task_Pydantic])
async def get_tasks(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    user = await get_current_user(token)
    return await Task_Pydantic.from_queryset(Task.filter(user_id=user.id))


@app.post("/tasks", response_model=Task_Pydantic)
async def create_task(task: TaskIn_Pydantic, credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    user = await get_current_user(token)
    task_obj = await Task.create(user_id=user.id, task_description=task.task_description, parent_task_id=task.parent_task_id)
    return await Task_Pydantic.from_tortoise_orm(task_obj)


@app.put("/tasks/{task_id}", response_model=Task_Pydantic)
async def update_task(task_id: int, task: TaskIn_Pydantic, credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    user = await get_current_user(token)
    task_obj = await Task.get(id=task_id, user_id=user.id)
    task_obj.task_description = task.task_description
    task_obj.parent_task_id = task.parent_task_id
    await task_obj.save()
    return await Task_Pydantic.from_tortoise_orm(task_obj)


@app.delete("/tasks/{task_id}")
async def delete_task(task_id: int, credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    user = await get_current_user(token)
    task_obj = await Task.get(id=task_id, user_id=user.id)
    await task_obj.delete()
    return {"message": "Task deleted"}
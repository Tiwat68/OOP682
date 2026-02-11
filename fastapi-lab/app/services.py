from fastapi import HTTPException  # แก้ไขตรงนี้
from .repositories import ITaskRepository
from .models import TaskCreate

class TaskService:
    def __init__(self, repo: ITaskRepository):
        self.repo = repo

    def get_tasks(self):
        return self.repo.get_all()

    def create_task(self, task_in: TaskCreate):
        # 1. เช็คก่อนว่าในฐานข้อมูลมีชื่อนี้หรือยัง
        existing_task = self.repo.get_by_title(task_in.title)
        
        # 2. ถ้าเจอ (ชื่อซ้ำ) ให้ Raise Error 400
        if existing_task:
            raise HTTPException(
                status_code=400, 
                detail="Task title already exists"
            )
            
        # 3. ถ้าไม่ซ้ำ ถึงจะสั่งสร้างจริง
        return self.repo.create(task_in)
    
    def update_task(self, task):
        return self.repo.update(task)
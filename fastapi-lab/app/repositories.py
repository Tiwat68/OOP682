from abc import ABC, abstractmethod
from typing import List , Optional
from .models import Task, TaskCreate

class ITaskRepository(ABC):
    
    @abstractmethod
    def get_all(self) -> List[Task]:
        pass

    @abstractmethod
    def create(self, task: TaskCreate) -> Task:
        pass
        
    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[Task]:
        pass
    
    @abstractmethod
    def update(self, task: Task) -> Task:
        pass

    @abstractmethod
    def get_by_title(self, title: str) -> Optional[Task]:
        pass
    
class InMemoryTaskRepository(ITaskRepository):
    def __init__(self):
        self.tasks = []
        self.current_id = 1

    def get_all(self) -> List[Task]:
        return self.tasks

    def create(self, task_in: TaskCreate) -> Task:
        task = Task(
            id=self.current_id,
            **task_in.dict()
        )
        self.tasks.append(task)
        self.current_id += 1
        return task

    def get_by_id(self, task_id: int) -> Optional[Task]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    
    
    
    
# app/repositories.py (เพิ่มต่อท้าย)
from sqlalchemy.orm import Session
from . import models_orm  # ต้องสร้าง SQLAlchemy Model แยก

# app/repositories.py

class SqlTaskRepository(ITaskRepository):
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[Task]:
        return self.db.query(models_orm.TaskORM).all()

    def create(self, task_in: TaskCreate) -> Task:
        db_task = models_orm.TaskORM(**task_in.model_dump()) # แนะนำใช้ model_dump()
        self.db.add(db_task)
        self.db.commit()
        self.db.refresh(db_task)
        return db_task
    
    # --- เพิ่ม 2 ฟังก์ชันนี้เข้าไปเพื่อให้คลาสสมบูรณ์ ---
    def get_by_id(self, task_id: int) -> Optional[Task]:
        return self.db.query(models_orm.TaskORM).filter(models_orm.TaskORM.id == task_id).first()
    
    def update(self, task: Task) -> Task:
        db_task = self.db.query(models_orm.TaskORM).filter(models_orm.TaskORM.id == task.id).first()
        if db_task:
            db_task.title = task.title
            db_task.description = task.description
            db_task.completed = task.completed
            self.db.commit()
            self.db.refresh(db_task)
            return db_task
        raise ValueError("Task not found")
    
    def get_by_title(self, title: str) -> Optional[Task]:
        return self.db.query(models_orm.TaskORM).filter(models_orm.TaskORM.title == title).first()
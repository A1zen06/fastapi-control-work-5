from typing import Dict, List, Optional
from app.schemas import TaskCreate, TaskStatus

class TaskStorage:
    def __init__(self):
        self.tasks: Dict[int, dict] = {}
        self._next_id = 1
    
    def create_task(self, task_data: TaskCreate, owner_id: int) -> dict:
        task_id = self._next_id
        self._next_id += 1
        
        task = {
            "id": task_id,
            "title": task_data.title,
            "description": task_data.description,
            "status": task_data.status.value,
            "priority": task_data.priority,
            "owner_id": owner_id
        }
        self.tasks[task_id] = task
        return task
    
    def get_user_tasks(self, owner_id: int, status: Optional[str] = None, 
                       min_priority: Optional[int] = None) -> List[dict]:
        tasks = [t for t in self.tasks.values() if t["owner_id"] == owner_id]
        
        if status:
            tasks = [t for t in tasks if t["status"] == status]
        
        if min_priority:
            tasks = [t for t in tasks if t["priority"] >= min_priority]
        
        return tasks
    
    def get_task(self, task_id: int) -> Optional[dict]:
        return self.tasks.get(task_id)
    
    def update_task_status(self, task_id: int, status: str) -> Optional[dict]:
        if task_id in self.tasks:
            self.tasks[task_id]["status"] = status
            return self.tasks[task_id]
        return None
    
    def delete_task(self, task_id: int) -> bool:
        if task_id in self.tasks:
            del self.tasks[task_id]
            return True
        return False
    
    def get_all_tasks(self) -> List[dict]:
        return list(self.tasks.values())
    
    def clear(self):
        """Для тестов"""
        self.tasks.clear()
        self._next_id = 1

# Глобальный экземпляр хранилища
task_storage = TaskStorage()
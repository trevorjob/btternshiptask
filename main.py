from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


app = FastAPI()

tasks = {}
employees = {}
task_assignments = {}

class Task(BaseModel):
    title: str
    priority: str

class Employee(BaseModel):
    name: str

class AssignTask(BaseModel):
    employeeId: int
    taskId: int


@app.post("/tasks")
def create_task(task: Task):
    task_id = len(tasks) + 1
    tasks[task_id] = {"title": task.title, "priority": task.priority, "status": "pending"}
    return {"id": task_id, **tasks[task_id]}


@app.post("/employees")
def register_employee(employee: Employee):
    employee_id = len(employees) + 1
    employees[employee_id] = employee.dict()
    return {"id": employee_id, **employee.dict()}


@app.post("/assign")
def assign_task(assignment: AssignTask):
    if assignment.taskId not in tasks:
        raise HTTPException(status_code=404, detail="Task does not exist")

    if assignment.taskId in task_assignments:
        raise HTTPException(status_code=400, detail="Task already assigned")

    if assignment.employeeId not in employees:
        raise HTTPException(status_code=404, detail="Employee does not exist")

    active_tasks = [t for t, e in task_assignments.items() if e == assignment.employeeId]
    if len(active_tasks) >= 3:
        raise HTTPException(status_code=400, detail="Employee already has 3 active tasks")

    task_assignments[assignment.taskId] = assignment.employeeId
    tasks[assignment.taskId]["status"] = "in_progress"
    return {"message": "Task assigned successfully"}


@app.get("/employees/{employee_id}/tasks")
def list_tasks(employee_id: int):
    if employee_id not in employees:
        raise HTTPException(status_code=404, detail="Employee does not exist")

    assigned_task_ids = [t for t, e in task_assignments.items() if e == employee_id]
    return [{"id": task_id, **tasks[task_id]} for task_id in assigned_task_ids]


@app.patch("/tasks/{task_id}/complete")
def complete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task does not exist")

    tasks[task_id]["status"] = "completed"
    task_assignments.pop(task_id, None)
    return {"message": "Task marked as completed"}


@app.delete("/assign/{task_id}")
def unassign_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task does not exist")

    if task_id not in task_assignments:
        raise HTTPException(status_code=400, detail="Task is not currently assigned")

    task_assignments.pop(task_id)
    tasks[task_id]["status"] = "pending"
    return {"message": "Task unassigned successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)

from datetime import datetime, timedelta
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import select, update
from db import get_db, get_table
from ai_engine import get_next_task_from_db
import pytz
from dotenv import load_dotenv
from fastapi_utils.tasks import repeat_every

load_dotenv()

app = FastAPI(title="AI Task Scheduler (Reflected DB)")

# ---------------------- CONFIG ----------------------
IST = pytz.timezone("Asia/Kolkata")

STATUS_MAP = {
    "completed": 109,
    "in_progress": 108,
    "pending": 107,
    "scheduled": 106
}

def now_ist():
    """Return current IST time"""
    return datetime.now(IST)

# ---------------------- TABLES ----------------------
Task = get_table("task")
User = get_table("employee")

# ---------------------- GLOBAL VARIABLE ----------------------
# Stores the last AI-scheduled task for overdue checking
ai_scheduled_task_ids: list[str] = []

# ---------------------- SCHEMAS ----------------------
class TaskUpdateStatus(BaseModel):
    task_id: str
    status: str
    assigned_to: Optional[int] = None

# ---------------------- ROUTES ----------------------

@app.get("/tasks/")
def list_tasks(db: Session = Depends(get_db)):
    """Fetch all tasks"""
    query = select(Task).order_by(Task.c.task_id)
    result = db.execute(query).fetchall()
    return [dict(row._mapping) for row in result]


@app.post("/tasks/update-status/")
async def update_task_status(payload: TaskUpdateStatus, db: Session = Depends(get_db)):
    """Update task status, calculate AI-predicted next task, and schedule timing."""
    global last_ai_scheduled_task_id

    task_id = payload.task_id
    assigned_to = payload.assigned_to
    task_status = STATUS_MAP.get(payload.status.lower(), payload.status)

    task_row = db.execute(select(Task).where(Task.c.task_id == task_id)).fetchone()
    if not task_row:
        raise HTTPException(status_code=404, detail="Task not found")

    task = dict(task_row._mapping)

    if task["task_status"] == 109:
        raise HTTPException(status_code=400, detail="This task is already marked as completed.")

    db.execute(
        update(Task)
        .where(Task.c.task_id == task_id)
        .values(task_status=task_status, assigned_to=assigned_to)
    )
    db.commit()

    if task_status == 109:
        completed_task_text = task.get("task_details", "")
        next_task, predicted_hours = get_next_task_from_db(completed_task_text, assigned_to)

        if next_task and predicted_hours:
            next_task_data = dict(next_task._mapping)

            predicted_duration = timedelta(hours=float(predicted_hours))

            start_time = now_ist()
            end_time = start_time + predicted_duration
            due_date = end_time  

            total_seconds = int(predicted_duration.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            duration_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"

            db.execute(
                update(Task)
                .where(Task.c.task_id == next_task_data["task_id"])
                .values(
                    start_time=start_time,
                    end_time=end_time,
                    due_date=due_date,
                    duration=duration_str,
                    task_status=106, 
                )
            )
            db.commit()

            if next_task_data["task_id"] not in ai_scheduled_task_ids:
                ai_scheduled_task_ids.append(next_task_data["task_id"])

            next_task_data["predicted_hours"] = round(float(predicted_hours), 2)
            next_task_data["due_date"] = due_date.strftime("%Y-%m-%d %H:%M:%S")

            return {
                "message": "✅ Task completed. Next relevant task suggested by AI.",
                "next_task": {
                    "task_id": next_task_data.get("task_id"),
                    "module": next_task_data.get("module"),
                    "task_details": next_task_data.get("task_details"),
                    "assigned_to": next_task_data.get("assigned_to"),
                    "task_status": next_task_data.get("task_status"),
                    "start_time": start_time.strftime("%Y-%m-%d %H:%M:%S"),
                    "end_time": end_time.strftime("%Y-%m-%d %H:%M:%S"),
                    "duration": duration_str,
                    "due_date": next_task_data.get("due_date"),
                    "predicted_hours": next_task_data.get("predicted_hours")
                }
            }

        return {"message": "✅ Task completed. No relevant pending task found for this employee."}

    return {"message": "Task status updated successfully"}

@app.get("/tasks/overdue")
async def get_overdue_ai_task(assigned_to: Optional[int] = None, db: Session = Depends(get_db)):
    """Check overdue status for ALL tasks scheduled by AI (task_status = 106)
       but allow filtering by assigned employee."""

    ist = pytz.timezone("Asia/Kolkata")
    now = datetime.now(ist)

    query = select(Task).where(
        Task.c.task_status == 106,
        Task.c.start_time.isnot(None),
        Task.c.end_time.isnot(None)
    )

    if assigned_to is not None:
        query = query.where(Task.c.assigned_to == assigned_to)

    result = db.execute(query).fetchall()

    if not result:
        return {"message": "⚠️ No AI-scheduled tasks found for this employee."}

    overdue_tasks = []

    for row in result:
        task = dict(row._mapping)

        start_time = task.get("start_time")
        end_time = task.get("end_time")
        due_date = task.get("due_date")

        if isinstance(start_time, datetime):
            start_time_obj = start_time
        else:
            start_time_obj = datetime.strptime(str(start_time), "%H:%M:%S").time()

        if isinstance(end_time, datetime):
            end_time_obj = end_time
        else:
            end_time_obj = datetime.strptime(str(end_time), "%H:%M:%S").time()

        if isinstance(due_date, datetime):
            due_dt = due_date.astimezone(IST)
        else:
            due_dt = IST.localize(datetime.combine(due_date, end_time_obj))

        if now > due_dt:
            overdue_hours = round((now - due_dt).total_seconds() / 3600, 2)

            overdue_tasks.append({
                "task_id": task["task_id"],
                "task_details": task.get("task_details"),
                "assigned_to": task.get("assigned_to"),
                "module": task.get("module"),
                "start_time": start_time_obj.strftime("%H:%M:%S") if isinstance(start_time_obj, datetime) else start_time_obj,
                "end_time": end_time_obj.strftime("%H:%M:%S") if isinstance(end_time_obj, datetime) else end_time_obj,
                "duration": task.get("duration"),
                "due_date": due_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "overdue_by_hours": overdue_hours
            })

    if not overdue_tasks:
        return {"message": "✅ No overdue tasks for this employee."}

    return {
        "message": "⚠️ Overdue AI-scheduled tasks found.",
        "count": len(overdue_tasks),
        "tasks": overdue_tasks
    }

@app.on_event("startup")
@repeat_every(seconds=2000)  
async def cron_check_overdue_tasks():
    global cron_overdue_results
    cron_overdue_results = []  

    db = next(get_db())

    result = db.execute(
        select(Task).where(
            Task.c.task_status == 106,
            Task.c.start_time.isnot(None),
            Task.c.end_time.isnot(None)
        )
    ).fetchall()

    if not result:
        cron_overdue_results.append({"message": "No AI-scheduled tasks found"})
        return

    ist = pytz.timezone("Asia/Kolkata")
    now = datetime.now(ist)

    for row in result:
        task = dict(row._mapping)

        start_time = task.get("start_time")
        end_time = task.get("end_time")
        due_date = task.get("due_date")

        if isinstance(start_time, datetime):
            start_time_obj = start_time
        else:
            start_time_obj = datetime.strptime(str(start_time), "%H:%M:%S").time()

        if isinstance(end_time, datetime):
            end_time_obj = end_time
        else:
            end_time_obj = datetime.strptime(str(end_time), "%H:%M:%S").time()

        if isinstance(due_date, datetime):
            due_dt = due_date.astimezone(ist)
        else:
            due_dt = ist.localize(datetime.combine(due_date, end_time_obj))

        if now > due_dt:
            overdue_hours = round((now - due_dt).total_seconds() / 3600, 2)

            data = {
                "task_id": task["task_id"],
                "overdue_by_hours": overdue_hours,
                "due_date": due_dt.strftime("%Y-%m-%d %H:%M:%S")
            }

            cron_overdue_results.append(data)
            print(f"[CRON] Overdue Task: {data}")

@app.get("/cron/overdue-log")
def get_cron_overdue_log():
    """View results of the last CRON overdue check."""
    return {
        "last_run_results": cron_overdue_results,
        "count": len(cron_overdue_results)
    }

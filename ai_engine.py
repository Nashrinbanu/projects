import torch
import random
from sentence_transformers import SentenceTransformer, util
from db import SessionLocal, get_table

model = SentenceTransformer('all-MiniLM-L6-v2')
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

Task = get_table("task")


def estimate_task_hours_ai(task_text: str) -> float:
    text = task_text.lower()

    # Lightweight / simple tasks
    if any(k in text for k in ["review", "check", "note", "verify", "test", "confirm", "analyze"]):
        return random.choice([0.5, 1, 1.5])
    # Medium tasks
    elif any(k in text for k in ["fix", "update", "debug", "resolve", "implement"]):
        return random.choice([1.5, 2, 2.5, 3])
    # Heavy tasks
    elif any(k in text for k in ["optimize", "refactor", "develop", "deploy", "configure"]):
        return random.choice([3, 4, 5])
    else:
        return random.choice([1, 2])

def get_next_task_from_db(completed_task_text: str, assigned_to: int):
    db = SessionLocal()
    try:
        result = db.execute(
            Task.select().where(
                Task.c.assigned_to == assigned_to,
                Task.c.task_status.in_([106, 107])
            )
        ).fetchall()

        if not result:
            return None, None

        completed_embed = model.encode(completed_task_text, convert_to_tensor=True)
        task_texts = [t.task_details for t in result]
        task_embeds = model.encode(task_texts, convert_to_tensor=True)

        similarities = util.cos_sim(completed_embed, task_embeds)[0]
        best_idx = int(similarities.argmax())
        best_task = result[best_idx]

        predicted_hours = estimate_task_hours_ai(best_task.task_details)
        return best_task, predicted_hours
    finally:
        db.close()

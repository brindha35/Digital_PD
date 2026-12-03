
from fastapi import FastAPI, UploadFile, File, HTTPException
from celery.result import AsyncResult
from pathlib import Path
import shutil
import os

from celery_app import celery_app
from tasks import ingest_document

app = FastAPI(title="Async Document Processing API")

UPLOAD_FOLDER = "data/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.post("/ingest", status_code=202)
async def ingest(file: UploadFile = File(...)):

    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    task = ingest_document.delay(file_path)

    return {
        "message": "Document queued successfully",
        "task_id": task.id,
        "status": "PENDING"
    }


@app.get("/ingest/{task_id}")
def get_ingestion_status(task_id: str):

    task_result = AsyncResult(task_id, app=celery_app)

    response = {
        "task_id": task_id,
        "status": task_result.status
    }

    if task_result.successful():
        response["result"] = task_result.result

    elif task_result.failed():
        response["error"] = str(task_result.result)

    return response

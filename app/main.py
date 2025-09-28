from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
import os, uuid, csv, json
from .config import settings
from .s3_client import S3Client

app = FastAPI(title="CSV → JSON Converter")

os.makedirs(settings.STORAGE_DIR, exist_ok=True)

#redirigir / a /docs
@app.get("/")
def read_root():
    return {"message": "Ir a /docs para usar la API"}

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Solo archivos .csv permitidos")

    uid = str(uuid.uuid4())
    filename = f"{uid}.json"
    # leer csv
    content = await file.read()
    try:
        text = content.decode("utf-8")
    except Exception:
        text = content.decode("latin-1")  # fallback

    reader = csv.DictReader(text.splitlines())
    rows = list(reader)

    local_path = os.path.join(settings.STORAGE_DIR, filename)
    with open(local_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)

    # si S3 está habilitado, subir
    if settings.S3_ENABLED:
        s3 = S3Client()
        with open(local_path, "rb") as fobj:
            s3_key = filename
            s3.upload_fileobj(fobj, settings.S3_BUCKET, s3_key)
        url = s3.get_object_url(settings.S3_BUCKET, s3_key)
    else:
        url = f"/files/{filename}"

    return {"id": uid, "filename": filename, "url": url, "rows": len(rows)}

@app.get("/files/{filename}")
def get_file(filename: str):
    path = os.path.join(settings.STORAGE_DIR, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    return FileResponse(path, media_type="application/json", filename=filename)

# servir también /get/files/{id} y aceptar id con o sin .json
@app.get("/get/files/{file_id}")
def get_file_by_id(file_id: str):
    # permitir tanto "id" como "id.json"
    filename = file_id if file_id.endswith(".json") else f"{file_id}.json"
    path = os.path.join(settings.STORAGE_DIR, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    return FileResponse(path, media_type="application/json", filename=filename)

@app.get("/_dev/list_files")
def list_files():
    files = []
    try:
        files = os.listdir(settings.STORAGE_DIR)
    except Exception as e:
        return {"error": str(e)}
    return {"storage_dir": settings.STORAGE_DIR, "files": files}


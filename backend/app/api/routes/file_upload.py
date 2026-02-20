from fastapi import APIRouter, UploadFile, File
from app.services.code_processor import process_code

router = APIRouter()


@router.post("/uploadfile/")
async def upload_code(file: UploadFile = File(...)):
    return await process_code(file)
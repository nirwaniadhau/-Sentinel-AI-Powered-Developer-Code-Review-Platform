from fastapi import FastAPI
from app.api.routes.analyze import router as analyze_router
from app.api.routes.file_upload import router as file_upload_router

app= FastAPI()
app.include_router(analyze_router)
app.include_router(file_upload_router)

@app.get("/")
async def root():
    return {"message": "Hello World"}

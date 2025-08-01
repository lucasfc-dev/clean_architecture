from fastapi import FastAPI, HTTPException,Request,Form,File,UploadFile,Depends
from fastapi.responses import StreamingResponse
from io import BytesIO
from pydantic import BaseModel
from pydantic_core import ValidationError
from typing import Optional

class DocForm(BaseModel):
    titulo: str
    file: UploadFile

class Item(BaseModel):
    name: str
    description: str = None
    price: float
    tax: float = None

app = FastAPI()

@app.get("/")
async def read_root():
    return {"message": "Hello, World!"}

@app.post("/item/")
async def read_item(request: Request):
    json = await request.json()
    try:
        item = Item(**json)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors())
    return {"item": item}

@app.post("/doc/")
async def create_doc(request: Request):
    try:
        form_data = await request.form()
        model = DocForm(**form_data)
        file_data = await model.file.read()
        buffer = BytesIO(file_data)
        return StreamingResponse(buffer, media_type=model.file.content_type, headers={"Content-Disposition": f"attachment; filename={model.file.filename}"})
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors())
    
    
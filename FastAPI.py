from fastapi import FastAPI
from pydantic import BaseModel
from invoice import process_invoices

app = FastAPI()

class ProcessRequest(BaseModel):
    folder_path: str
    output_path: str

@app.get("/")
def read_root():
    return {"message": "Welcome to the Invoice Processing API"}

@app.post("/process/")
def process_endpoint(req: ProcessRequest):
    return process_invoices(req.folder_path, req.output_path)

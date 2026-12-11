from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from modeling import make_model, export_model, stl_to_glb
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
OUT.mkdir(exist_ok=True)
app = FastAPI(title='Model Lab MVP')

class GenerateRequest(BaseModel):
    model: str
    width: float = Field(ge=5, le=500)
    depth: float = Field(ge=5, le=500)
    height: float = Field(ge=5, le=500)
    units: str = 'mm'

@app.post('/api/generate')
def generate(data: GenerateRequest):
    if data.units not in {'mm','cm','in'}:
        raise HTTPException(400, 'Use mm, cm or in.')
    factor = {'mm': 1, 'cm': 10, 'in': 25.4}[data.units]
    dims = [data.width*factor, data.depth*factor, data.height*factor]
    try:
        mesh = make_model(data.model, *dims)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    ident = uuid4().hex[:12]
    for ext in ('stl','glb'):
        export_model(mesh, OUT / f'{ident}.{ext}')
    return {'id':ident, 'stl':f'/api/download/{ident}.stl', 'glb':f'/api/download/{ident}.glb', 'triangle_count':len(mesh.faces), 'message':'Generated from editable dimensions. Photo is a reference only.'}

@app.post('/api/convert')
async def convert(file: UploadFile = File(...)):
    if not (file.filename or '').lower().endswith('.stl'):
        raise HTTPException(400, 'Please select an STL file.')
    raw = await file.read(10_000_001)
    if len(raw) > 10_000_000:
        raise HTTPException(413, 'File exceeds 10 MB limit.')
    ident = uuid4().hex[:12]
    source = OUT / f'{ident}.stl'
    source.write_bytes(raw)
    try:
        stl_to_glb(source, OUT / f'{ident}.glb')
    except Exception as exc:
        source.unlink(missing_ok=True)
        raise HTTPException(422, f'Invalid STL: {exc}')
    return {'glb':f'/api/download/{ident}.glb'}

@app.get('/api/download/{filename}')
def download(filename: str):
    if '/' in filename or '\\' in filename or not filename.endswith(('.stl','.glb')):
        raise HTTPException(404)
    path = OUT / filename
    if not path.is_file():
        raise HTTPException(404)
    return FileResponse(path, filename=filename, media_type='application/octet-stream')

app.mount('/', StaticFiles(directory=ROOT / 'static', html=True), name='static')

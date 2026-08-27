from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from src.data_service import get_assets_by_client, get_clients, get_top_risk_assets, score_asset

app = FastAPI(title="Global Peril Diagnostics Demo", version="0.2.0")
PROJECT_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = PROJECT_DIR / "static"
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False, allow_methods=["GET"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/", include_in_schema=False)
def frontend(): return FileResponse(STATIC_DIR / "index.html")

@app.get("/api/perils")
def perils(): return {"perils": [{"name":"Wildfire","enabled":True},{"name":"Earthquake","enabled":False},{"name":"Flood","enabled":False}]}

@app.get("/api/clients")
def clients(): return {"clients": get_clients()}

@app.get("/api/clients/{client_name}/assets")
def assets(client_name: str): return {"client":client_name,"assets":get_assets_by_client(client_name)}

@app.get("/api/assets/{asset_id}/scores")
def scores(asset_id: str, peril: str = Query("wildfire")):
    try: return score_asset(asset_id, peril)
    except ValueError as e: raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/clients/{client_name}/top-risk-assets")
def top_assets(client_name: str, peril: str = Query("wildfire")):
    try: return {"client":client_name,"peril":peril.title(),"assets":get_top_risk_assets(client_name, peril)}
    except ValueError as e: raise HTTPException(status_code=400, detail=str(e))

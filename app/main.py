\
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import math, os

app = FastAPI(title="WeedPal Prototype", version="0.0.2")

# Serve static files (JS/CSS) and index page
app.mount("/static", StaticFiles(directory="static"), name="static")

# CORS (so a separate frontend could also call this API if needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Models ----
class ScoreRequest(BaseModel):
    user_factors: List[float]
    strain_factors: List[float]

class StrainIn(BaseModel):
    name: str
    factors: List[float]

class Strain(StrainIn):
    id: int

# ---- In-memory "database" ----
_strains: List[Strain] = []
_next_id: int = 1

# ---- Utilities ----
def cosine(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x*y for x, y in zip(a, b))
    na = math.sqrt(sum(x*x for x in a))
    nb = math.sqrt(sum(y*y for y in b))
    return dot / (na*nb) if na and nb else 0.0

# ---- Routes ----
@app.get("/health")
def health():
    return {"ok": True}

@app.post("/score")
def score(req: ScoreRequest):
    return {"similarity": cosine(req.user_factors, req.strain_factors)}

@app.get("/strains")
def list_strains():
    return _strains

@app.post("/strains", status_code=201)
def create_strain(payload: StrainIn):
    global _next_id
    new = Strain(id=_next_id, name=payload.name, factors=payload.factors)
    _strains.append(new)
    _next_id += 1
    return new

# Simple index page (served at "/")
@app.get("/", response_class=HTMLResponse)
def index():
    # Minimal HTML shell that loads our static JS
    return """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>WeedPal Prototype</title>
  <style>
    body { font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif; margin: 24px; }
    .card { max-width: 720px; padding: 20px; border-radius: 16px; box-shadow: 0 8px 24px rgba(0,0,0,0.08); margin-bottom: 20px; }
    h1 { margin-top: 0; }
    label { display:block; font-weight:600; margin: 8px 0 4px; }
    input, textarea { width: 100%; padding: 10px; border-radius: 8px; border: 1px solid #ccc; }
    button { padding: 10px 14px; border-radius: 10px; border: 0; cursor: pointer; }
    .primary { background: black; color: white; }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    pre { background: #f6f8fa; padding: 12px; border-radius: 10px; overflow-x: auto; }
    .muted { color: #666; }
  </style>
</head>
<body>
  <div class="card">
    <h1>WeedPal Prototype</h1>
    <p class="muted">A tiny demo: add a strain in memory and compute a similarity score.</p>
  </div>

  <div class="card">
    <h2>Add a Strain</h2>
    <label>Name</label>
    <input id="strainName" placeholder="Blue Dream" />
    <label>Factors (comma-separated numbers)</label>
    <input id="strainFactors" placeholder="0.3, 0.7, 0.5" />
    <div style="margin-top:12px;">
      <button class="primary" onclick="addStrain()">Add Strain</button>
    </div>
    <div id="addStrainResult"></div>
  </div>

  <div class="card">
    <h2>Strains</h2>
    <div style="margin-bottom:12px;">
      <button onclick="loadStrains()">Refresh List</button>
    </div>
    <pre id="strainsPre">[]</pre>
  </div>

  <div class="card">
    <h2>Score Similarity</h2>
    <div class="row">
      <div>
        <label>User Factors</label>
        <input id="userFactors" placeholder="0.2, 0.8, 0.4" />
      </div>
      <div>
        <label>Strain Factors</label>
        <input id="scoreStrainFactors" placeholder="0.3, 0.7, 0.5" />
      </div>
    </div>
    <div style="margin-top:12px;">
      <button class="primary" onclick="computeScore()">Compute</button>
    </div>
    <pre id="scoreResult">{}</pre>
  </div>

  <script src="/static/script.js"></script>
</body>
</html>
"""

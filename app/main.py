from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import create_tables
from app.routers import analytics, data, etl


app = FastAPI(
    title="ETL Data Processing and Visualization System",
    description="Diploma prototype for ETL-based data processing and visualization.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

app.include_router(data.router)
app.include_router(analytics.router)
app.include_router(etl.router)


@app.on_event("startup")
def on_startup():
    create_tables()


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/health")
def health():
    return {"status": "ok"}

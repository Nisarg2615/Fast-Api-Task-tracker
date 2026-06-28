import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

from backend.database import engine, Base
from backend.routers import tasks

load_dotenv()

APP_TITLE = os.getenv("APP_TITLE", "Task Tracker API")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(
    title=APP_TITLE,
    description="A clean REST API for managing tasks. Built with FastAPI + SQLite.",
    version=APP_VERSION,
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan
)

static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui():
    return HTMLResponse(
        """<!DOCTYPE html>
<html>
<head>
    <link rel="stylesheet" href="/static/swagger/swagger-ui.css">
</head>
<body>
    <div id="swagger-ui"></div>
    <script src="/static/swagger/swagger-ui-bundle.js"></script>
    <script>
        SwaggerUIBundle({
            url: "/openapi.json",
            dom_id: "#swagger-ui",
            presets: [SwaggerUIBundle.presets.apis],
            layout: "BaseLayout"
        });
    </script>
</body>
</html>"""
    )

@app.get("/redoc", include_in_schema=False)
async def redoc():
    return HTMLResponse(
        f"""<!DOCTYPE html>
<html>
<head>
    <title>{APP_TITLE} - ReDoc</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
</head>
<body>
    <div id="redoc"></div>
    <script src="https://cdn.jsdelivr.net/npm/redoc@next/bundles/redoc.standalone.js"></script>
    <script>Redoc.init("/openapi.json", {{}}, document.getElementById("redoc"));</script>
</body>
</html>"""
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again."}
    )

app.include_router(tasks.router)

@app.get("/")
async def health_check():
    return {
        "status": "ok",
        "message": "Task Tracker API is running",
        "version": APP_VERSION
    }

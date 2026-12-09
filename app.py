
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from jobfeed.feed import load, search

app = FastAPI(
    title="Beep Fresher Job Feed API",
    description="Search fresher-friendly jobs by city and role.",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "message": "Job Feed API is running",
        "docs": "/docs",
        "dashboard": "/dashboard",
    }


@app.get("/jobs")
def get_jobs(
    city: str | None = None,
    q: str | None = None,
    fresher_only: bool = True,
):
    jobs = load()
    results = search(
        jobs,
        city=city,
        role_contains=q,
        fresher_only=fresher_only,
    )
    return {"count": len(results), "jobs": results}


@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return FileResponse(
        Path(__file__).parent / "dashboard.html"
    )

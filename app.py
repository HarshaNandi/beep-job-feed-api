
from fastapi import FastAPI, Query
from jobfeed.feed import load, search

app = FastAPI(
    title="Beep Fresher Job Feed API",
    description="Search fresher-friendly jobs by city and role.",
    version="1.0.0",
)


@app.get("/")
def home():
    return {"message": "Job Feed API is running", "docs": "/docs"}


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

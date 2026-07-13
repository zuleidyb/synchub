from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routers import systems, jobs

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SyncHub",
    description="A small integration/ETL monitoring platform demonstrating "
    "sync between two systems with mismatched schemas.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(systems.router)
app.include_router(jobs.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
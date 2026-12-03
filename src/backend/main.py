import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from routers import health, maps

init_db()

app = FastAPI(title="Robot Map API", description="Speichert und liefert Karten vom TurtleBot3", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET"],
)

# Routers
app.include_router(health.router)
app.include_router(maps.router)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
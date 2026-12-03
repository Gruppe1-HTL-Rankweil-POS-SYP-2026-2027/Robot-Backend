import uvicorn
from fastapi import FastAPI

from database import init_db
from routers import health, maps

init_db()

app = FastAPI(title="Robot Map API", description="Speichert und liefert Karten vom TurtleBot3", version="1.0.0")

# Routers
app.include_router(health.router)
app.include_router(maps.router)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
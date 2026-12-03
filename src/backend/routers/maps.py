from fastapi import APIRouter, Header, HTTPException, status
from fastapi_restful.cbv import cbv

from database import load_seed_data
from models.map import DBMap, now
from routers.base import BaseAPI
from schemas.map import CreateMapRequest, Map, MapSummary
from security import check_api_key

router = APIRouter(tags=["Maps"])


@cbv(router)
class MapAPI(BaseAPI):
    @router.get("/maps", response_model=list[MapSummary])
    def get_maps(self):
        return self.db.query(DBMap).order_by(DBMap.id).all()

    @router.get("/maps/{map_id}", response_model=Map)
    def get_map(self, map_id: int):
        return self.get_or_404(DBMap, map_id)

    @router.post("/maps", response_model=MapSummary, status_code=status.HTTP_201_CREATED)
    def create_map(self, request: CreateMapRequest, x_api_key: str | None = Header(default=None)):
        check_api_key(x_api_key)
        if len(request.data) != request.width * request.height:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "data must have width * height cells")

        name = request.name or f"{request.source.value} {request.recorded_at:%Y-%m-%d %H:%M:%S}"
        db_map = DBMap(**request.model_dump(exclude={"name"}), name=name, created_at=now())
        self.db.add(db_map)
        self.db.commit()
        return db_map

    @router.delete("/maps/{map_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_map(self, map_id: int, x_api_key: str | None = Header(default=None)):
        check_api_key(x_api_key)
        db_map = self.get_or_404(DBMap, map_id)
        self.db.delete(db_map)
        self.db.commit()

    @router.post("/flush", tags=["Admin"])
    def flush(self, x_api_key: str | None = Header(default=None)):
        check_api_key(x_api_key)
        load_seed_data(self.db)
        return {"status": "ok", "maps": self.db.query(DBMap).count()}
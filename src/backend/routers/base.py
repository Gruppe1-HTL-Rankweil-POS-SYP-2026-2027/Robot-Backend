from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db


class BaseAPI:
    db: Session = Depends(get_db)

    def get_or_404(self, model, item_id: int):
        item = self.db.get(model, item_id)
        if item is None:
            raise HTTPException(404, f"Entry in '{model.__tablename__}' with ID {item_id} not found")
        return item
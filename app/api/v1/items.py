from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/v1/items", tags=["items"])


class Item(BaseModel):
    id: int
    name: str
    price: float


DB = {}


@router.post("/", response_model=Item)
def create_item(item: Item):
    if item.id in DB:
        raise HTTPException(status_code=400, detail="Item exists")
    DB[item.id] = item
    return item


@router.get("/{item_id}", response_model=Item)
def get_item(item_id: int):
    it = DB.get(item_id)
    if not it:
        raise HTTPException(status_code=404, detail="Not found")
    return it


@router.get("/", response_model=list[Item])
def list_items():
    return list(DB.values())
from fastapi import APIRouter, HTTPException

from backend.models.schemas import ShoppingRequest, ShoppingResponse
from backend.agent.orchestrator import process_shopping_list

router = APIRouter(prefix="/api", tags=["shopping"])


@router.post("/search", response_model=ShoppingResponse)
async def search_items(request: ShoppingRequest):
    if not request.items:
        raise HTTPException(status_code=400, detail="Shopping list is empty")
    if len(request.items) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 items per request")

    item_names = [item.name.strip() for item in request.items if item.name.strip()]
    if not item_names:
        raise HTTPException(status_code=400, detail="No valid item names provided")

    result = await process_shopping_list(item_names)
    return result


@router.get("/health")
async def health_check():
    from backend.config import DEMO_MODE
    return {"status": "ok", "demo_mode": DEMO_MODE}

import logging
import time

from backend.models.schemas import ShoppingResponse, ItemSearchResult
from backend.agent.classifier import classify_items
from backend.agent.platform_selector import select_platforms
from backend.agent.product_searcher import search_products

logger = logging.getLogger(__name__)


async def process_shopping_list(item_names: list[str]) -> ShoppingResponse:
    start = time.time()

    # Step 1: Classify items
    logger.info("Step 1 — Classifying %d items", len(item_names))
    classifications = await classify_items(item_names)

    # Step 2: Select platforms
    logger.info("Step 2 — Selecting platforms")
    selections = await select_platforms(classifications)

    # Step 3: Search products
    logger.info("Step 3 — Searching products")
    product_map = search_products(selections)

    # Step 4: Assemble response
    results = []
    sel_map = {s.item_name: s for s in selections}
    for sel in selections:
        products = product_map.get(sel.item_name, [])
        results.append(ItemSearchResult(
            item=sel.item_name,
            category=sel.category,
            intent=sel.intent,
            platforms=sel.platforms,
            results=products,
        ))

    elapsed = time.time() - start
    logger.info("Pipeline completed in %.2f seconds", elapsed)

    return ShoppingResponse(results=results)

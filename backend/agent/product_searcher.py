import json
import logging
from pathlib import Path

from backend.models.schemas import PlatformSelection, ProductResult

logger = logging.getLogger(__name__)

MOCK_DATA_PATH = Path(__file__).parent.parent / "data" / "mock_products.json"

_catalog: dict | None = None


def _load_catalog() -> dict:
    global _catalog
    if _catalog is None:
        with open(MOCK_DATA_PATH, "r") as f:
            _catalog = json.load(f)
    return _catalog


def _match_products(item_name: str, platform: str, catalog: dict) -> list[ProductResult]:
    platform_products = catalog.get(platform, [])
    name_lower = item_name.lower()
    tokens = name_lower.split()

    results = []
    for product in platform_products:
        keywords = [kw.lower() for kw in product["keywords"]]
        if any(token in keywords for token in tokens) or any(kw in name_lower for kw in keywords):
            results.append(ProductResult(
                platform=platform,
                product_name=product["product_name"],
                price=product["price"],
                delivery=product["delivery"],
                image=product["image"],
                link=product["link"],
            ))

    return results


def search_products(selections: list[PlatformSelection]) -> dict[str, list[ProductResult]]:
    catalog = _load_catalog()
    results: dict[str, list[ProductResult]] = {}

    for sel in selections:
        item_results = []
        for platform in sel.platforms:
            matches = _match_products(sel.item_name, platform, catalog)
            item_results.extend(matches)

        if not item_results:
            for platform in sel.platforms:
                item_results.append(ProductResult(
                    platform=platform,
                    product_name=f"{sel.item_name} (search result)",
                    price="Check site for price",
                    delivery="Varies",
                    image=f"https://placehold.co/200x200?text={sel.item_name.replace(' ', '+')}",
                    link=f"https://www.google.com/search?q={sel.item_name.replace(' ', '+')}+{platform.replace(' ', '+')}",
                ))

        results[sel.item_name] = item_results

    return results

import json
import logging

from openai import AsyncOpenAI

from backend.config import OPENAI_API_KEY, OPENAI_MODEL, OPENAI_TEMPERATURE, DEMO_MODE
from backend.models.schemas import ClassificationResult, PlatformSelection

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a shopping platform selector. Given classified shopping items, select the 2 best platforms for each item.

Available platforms: Amazon, Walmart, BestBuy, eBay, Facebook Marketplace, Weee

Platform selection rules:
- Food & Grocery -> Amazon, Walmart
- Health & Nutrition -> Amazon, Walmart
- Electronics (new) -> Amazon, BestBuy
- Electronics (used/budget) -> eBay, Facebook Marketplace
- Asian Grocery -> Weee, Amazon
- Clothing & Fashion -> Amazon, Walmart
- Second-hand Goods -> eBay, Facebook Marketplace
- Home & Kitchen -> Amazon, Walmart
- Other -> Amazon, Walmart

Consider the intent to refine the selection. For example, if intent suggests budget or used items, prefer eBay/Facebook Marketplace.

Respond with JSON: {"selections": [{"item_name": "...", "platforms": ["...", "..."]}]}
Only output valid JSON."""

PLATFORM_MAP = {
    "Food & Grocery": ["Amazon", "Walmart"],
    "Health & Nutrition": ["Amazon", "Walmart"],
    "Electronics": ["Amazon", "BestBuy"],
    "Asian Grocery": ["Weee", "Amazon"],
    "Clothing & Fashion": ["Amazon", "Walmart"],
    "Second-hand Goods": ["eBay", "Facebook Marketplace"],
    "Home & Kitchen": ["Amazon", "Walmart"],
    "Local Service": ["Amazon", "Walmart"],
    "Other": ["Amazon", "Walmart"],
}


def _demo_select(cls: ClassificationResult) -> PlatformSelection:
    intent_lower = cls.intent.lower()
    if any(kw in intent_lower for kw in ["used", "refurbished", "budget", "cheap", "second"]):
        platforms = ["eBay", "Facebook Marketplace"]
    else:
        platforms = PLATFORM_MAP.get(cls.category, ["Amazon", "Walmart"])
    return PlatformSelection(
        item_name=cls.item_name,
        category=cls.category,
        intent=cls.intent,
        platforms=platforms,
    )


async def select_platforms(classifications: list[ClassificationResult]) -> list[PlatformSelection]:
    if DEMO_MODE:
        logger.info("Running in DEMO mode — using rule-based platform selection")
        return [_demo_select(c) for c in classifications]

    client = AsyncOpenAI(api_key=OPENAI_API_KEY)
    items_desc = "\n".join(
        f"- {c.item_name} | category: {c.category} | intent: {c.intent}"
        for c in classifications
    )
    user_msg = f"Select platforms for these items:\n{items_desc}"

    try:
        response = await client.chat.completions.create(
            model=OPENAI_MODEL,
            temperature=OPENAI_TEMPERATURE,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg},
            ],
        )
        data = json.loads(response.choices[0].message.content)
        cls_map = {c.item_name: c for c in classifications}
        results = []
        for item in data.get("selections", []):
            name = item["item_name"]
            c = cls_map.get(name, classifications[0])
            results.append(PlatformSelection(
                item_name=name,
                category=c.category,
                intent=c.intent,
                platforms=item.get("platforms", ["Amazon", "Walmart"])[:2],
            ))
        return results
    except Exception as e:
        logger.error("GPT platform selection failed: %s — falling back to demo mode", e)
        return [_demo_select(c) for c in classifications]

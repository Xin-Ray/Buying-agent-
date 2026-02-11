import json
import logging

from openai import AsyncOpenAI

from backend.config import OPENAI_API_KEY, OPENAI_MODEL, OPENAI_TEMPERATURE, DEMO_MODE
from backend.models.schemas import ClassificationResult

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a shopping item classifier. Given a list of item names, classify each into:
- category: one of "Food & Grocery", "Health & Nutrition", "Electronics", "Home & Kitchen", "Clothing & Fashion", "Second-hand Goods", "Asian Grocery", "Local Service", "Other"
- intent: a short phrase describing the likely use case (e.g. "Gym supplement", "Daily cooking", "Home office setup", "Gift", "Winter wear")

Respond with a JSON object: {"classifications": [{"item_name": "...", "category": "...", "intent": "..."}]}
Only output valid JSON. No markdown, no explanation."""

DEMO_CLASSIFICATIONS = {
    "protein powder": ("Health & Nutrition", "Gym supplement"),
    "blueberries": ("Food & Grocery", "Daily cooking / healthy snack"),
    "headphones": ("Electronics", "Music / daily commute"),
    "keyboard": ("Electronics", "Home office setup"),
    "rice": ("Asian Grocery", "Daily cooking"),
    "jacket": ("Clothing & Fashion", "Winter wear"),
    "laptop": ("Electronics", "Work / school"),
    "monitor": ("Electronics", "Home office setup"),
    "vitamin": ("Health & Nutrition", "Daily health supplement"),
    "noodles": ("Asian Grocery", "Daily cooking"),
    "tofu": ("Asian Grocery", "Daily cooking"),
    "dumplings": ("Asian Grocery", "Daily cooking"),
}


def _demo_classify(item_name: str) -> ClassificationResult:
    name_lower = item_name.lower().strip()
    for keyword, (category, intent) in DEMO_CLASSIFICATIONS.items():
        if keyword in name_lower:
            return ClassificationResult(item_name=item_name, category=category, intent=intent)
    return ClassificationResult(item_name=item_name, category="Other", intent="General purchase")


async def classify_items(item_names: list[str]) -> list[ClassificationResult]:
    if DEMO_MODE:
        logger.info("Running in DEMO mode — using hardcoded classifications")
        return [_demo_classify(name) for name in item_names]

    client = AsyncOpenAI(api_key=OPENAI_API_KEY)
    user_msg = "Classify these items:\n" + "\n".join(f"- {name}" for name in item_names)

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
        results = []
        for item in data.get("classifications", []):
            results.append(ClassificationResult(
                item_name=item["item_name"],
                category=item.get("category", "Other"),
                intent=item.get("intent", "General purchase"),
            ))
        return results
    except Exception as e:
        logger.error("GPT classification failed: %s — falling back to demo mode", e)
        return [_demo_classify(name) for name in item_names]

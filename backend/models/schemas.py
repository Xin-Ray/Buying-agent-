from pydantic import BaseModel


class ShoppingItem(BaseModel):
    name: str


class ShoppingRequest(BaseModel):
    items: list[ShoppingItem]


class ClassificationResult(BaseModel):
    item_name: str
    category: str
    intent: str


class PlatformSelection(BaseModel):
    item_name: str
    category: str
    intent: str
    platforms: list[str]


class ProductResult(BaseModel):
    platform: str
    product_name: str
    price: str
    delivery: str
    image: str
    link: str


class ItemSearchResult(BaseModel):
    item: str
    category: str
    intent: str
    platforms: list[str]
    results: list[ProductResult]


class ShoppingResponse(BaseModel):
    results: list[ItemSearchResult]

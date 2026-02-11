# Shopping AI Agent — Setup & Usage Guide

## Prerequisites

- Python 3.10+
- (Optional) OpenAI API key for GPT-powered classification

## Installation

```bash
# Clone the repository
git clone https://github.com/Xin-Ray/Buying-agent-.git
cd Buying-agent-

# Install dependencies
pip install -r requirements.txt

# Configure environment (optional)
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY if you want real AI classification
```

## Environment Variables

| Variable          | Required | Default           | Description                         |
| ----------------- | -------- | ----------------- | ----------------------------------- |
| `OPENAI_API_KEY`  | No       | (empty)           | OpenAI API key for GPT calls        |
| `OPENAI_MODEL`    | No       | `gpt-3.5-turbo`   | Model to use for classification     |

**Demo mode** activates automatically when `OPENAI_API_KEY` is missing or set to the placeholder value. In demo mode, the agent uses hardcoded classification rules and a built-in platform mapping table instead of GPT.

## Running the Server

```bash
# Development (with auto-reload)
uvicorn backend.main:app --reload

# Production
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Open your browser at **http://localhost:8000**.

## How to Use

1. **Add items** — Type a product name (e.g. "protein powder") and click **Add** or press Enter
2. **Build your list** — Add as many items as you want (max 20 per search)
3. **Click Search All** — The AI Agent processes your list through a 4-step pipeline
4. **View results** — Each item shows its classification, recommended platforms, and product cards
5. **Buy** — Click "Buy now" on any product card to go directly to the retailer

## API Reference

### `GET /api/health`

Health check endpoint.

**Response:**
```json
{
  "status": "ok",
  "demo_mode": true
}
```

### `POST /api/search`

Main search endpoint. Sends your shopping list through the AI Agent pipeline.

**Request:**
```json
{
  "items": [
    { "name": "protein powder" },
    { "name": "headphones" }
  ]
}
```

**Response:**
```json
{
  "results": [
    {
      "item": "protein powder",
      "category": "Health & Nutrition",
      "intent": "Gym supplement",
      "platforms": ["Amazon", "Walmart"],
      "results": [
        {
          "platform": "Amazon",
          "product_name": "Optimum Nutrition Gold Standard 100% Whey Protein Powder",
          "price": "$29.99",
          "delivery": "Arrives Tomorrow",
          "image": "https://placehold.co/200x200?text=Protein+Powder",
          "link": "https://www.amazon.com/dp/B000QSNYGI"
        },
        {
          "platform": "Walmart",
          "product_name": "Equate Whey Protein Powder, Chocolate, 2 lb",
          "price": "$18.98",
          "delivery": "Pickup Today",
          "image": "https://placehold.co/200x200?text=Equate+Protein",
          "link": "https://www.walmart.com/ip/protein-powder"
        }
      ]
    }
  ]
}
```

**Error responses:**

| Status | Detail                          |
| ------ | ------------------------------- |
| 400    | Shopping list is empty           |
| 400    | Maximum 20 items per request     |
| 400    | No valid item names provided     |

## Agent Pipeline

The AI Agent processes each search through 4 sequential steps:

```
User Input → Step 1: Classify → Step 2: Select Platforms → Step 3: Search → Step 4: Response
```

### Step 1 — Classification

Each item is classified by category and intent:

| Category              | Example Items                     |
| --------------------- | --------------------------------- |
| Food & Grocery        | blueberries, milk, bread          |
| Health & Nutrition    | protein powder, vitamins          |
| Electronics           | headphones, keyboard, laptop      |
| Asian Grocery         | rice, tofu, dumplings, noodles    |
| Clothing & Fashion    | jacket, sneakers                  |
| Second-hand Goods     | vintage items                     |

### Step 2 — Platform Selection

The agent selects the 2 best platforms per item:

| Category              | Platforms                         |
| --------------------- | --------------------------------- |
| Food & Grocery        | Amazon + Walmart                  |
| Health & Nutrition    | Amazon + Walmart                  |
| Electronics           | Amazon + BestBuy                  |
| Asian Grocery         | Weee + Amazon                     |
| Clothing & Fashion    | Amazon + Walmart                  |
| Second-hand Goods     | eBay + Facebook Marketplace       |

### Step 3 — Product Search

In the current MVP, products are matched from a mock catalog (`backend/data/mock_products.json`). When no match is found, a fallback result with a Google search link is generated.

### Step 4 — Response Assembly

All results are assembled into a unified JSON structure and returned to the frontend.

## Project Architecture

```
frontend/           Pure display layer — no logic
    │
    ▼ POST /api/search
    │
backend/
    ├── routers/    HTTP endpoint validation
    ├── agent/
    │   ├── orchestrator.py       Coordinates the pipeline
    │   ├── classifier.py         GPT or demo classification
    │   ├── platform_selector.py  GPT or rule-based selection
    │   └── product_searcher.py   Mock catalog search
    └── models/     Pydantic schemas (request ↔ response contracts)
```

## Demo Mode vs GPT Mode

| Feature                 | Demo Mode              | GPT Mode                 |
| ----------------------- | ---------------------- | ------------------------ |
| Classification          | Keyword matching       | OpenAI GPT               |
| Platform selection      | Rule-based lookup      | OpenAI GPT               |
| Product search          | Mock catalog           | Mock catalog             |
| API key required        | No                     | Yes                      |
| Response time           | < 1 second             | 3-8 seconds              |
| Edge case handling      | Limited                | Flexible                 |

## Extending the Mock Catalog

Edit `backend/data/mock_products.json` to add products. Each platform entry has:

```json
{
  "keywords": ["protein", "powder", "whey"],
  "product_name": "Product Display Name",
  "price": "$29.99",
  "delivery": "Arrives Tomorrow",
  "image": "https://placehold.co/200x200?text=Label",
  "link": "https://retailer.com/product-page"
}
```

The searcher matches user input tokens against the `keywords` array.

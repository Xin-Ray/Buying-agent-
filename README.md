# Shopping AI Agent — Product Documentation

> A Personal Consumption Agent that goes beyond price comparison.
> This is not a shopping list app — it's a **Shopping Operating System**.

**MVP v0.1 is live.** See [USAGE.md](USAGE.md) for setup and running instructions.

---

## Table of Contents

- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Document 1: MVP Product Specification (v0.1)](#document-1-mvp-product-specification-v01)
  - [Objective](#objective)
  - [Core Principles](#core-principles)
  - [MVP Architecture](#mvp-architecture)
    - [Frontend (Minimal)](#1-frontend-minimal)
    - [AI Agent Workflow (Core)](#2-ai-agent-workflow-core)
  - [Out of Scope for MVP](#out-of-scope-for-mvp)
  - [MVP Success Metrics](#mvp-success-metrics)
- [Document 2: Final Vision — Shopping AI Operating System](#document-2-final-vision--shopping-ai-operating-system)
  - [Vision](#vision)
  - [iOS Widget](#ios-widget)
  - [Smart Inquiry Mechanism](#smart-inquiry-mechanism-agent-guided-dialogue)
  - [Preference Learning System](#preference-learning-system)
  - [One-Click Purchase System](#one-click-purchase-system)
  - [Offline Mode](#offline-mode)
  - [Second-Hand Platform Integration](#second-hand-platform-integration)
  - [Full Architecture](#full-architecture)
  - [Product Positioning](#product-positioning)

---

## Project Structure

```
├── README.md                          # Product documentation (this file)
├── USAGE.md                           # Setup & running guide
├── requirements.txt                   # Python dependencies
├── .env.example                       # Environment variable template
│
├── backend/
│   ├── main.py                        # FastAPI entry point
│   ├── config.py                      # Settings (API key, model, demo mode)
│   ├── models/
│   │   └── schemas.py                 # Pydantic request/response models
│   ├── agent/
│   │   ├── classifier.py              # Step 1: GPT item classification
│   │   ├── platform_selector.py       # Step 2: GPT platform selection
│   │   ├── product_searcher.py        # Step 3: Mock product search
│   │   └── orchestrator.py            # Pipeline coordinator (Steps 1→4)
│   ├── routers/
│   │   └── shopping.py                # POST /api/search endpoint
│   └── data/
│       └── mock_products.json         # Mock product catalog
│
└── frontend/
    ├── index.html                     # Single-page app
    ├── styles.css                     # iOS Reminders-inspired UI
    └── app.js                         # Client-side logic
```

---

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env                   # optional: add your OPENAI_API_KEY
uvicorn backend.main:app --reload
# Open http://localhost:8000
```

Works out of the box in **demo mode** (no API key needed). Add `OPENAI_API_KEY` in `.env` for real GPT classification.

---

## Document 1: MVP Product Specification (v0.1)

### Objective

Build an AI Agent-driven shopping list assistant that achieves:

- User adds items to a shopping list
- Agent **automatically classifies** items
- Agent **automatically selects** the best platform
- Agent **calls APIs** to fetch product data
- Frontend **only displays** results

```
Frontend  = Display Layer
AI Agent  = Decision Layer + Execution Layer
```

---

### Core Principles

> **All decision-making is handled by the AI Agent.**
> The frontend performs no logic — it only handles data input and display.

---

### MVP Architecture

#### 1. Frontend (Minimal)

A clean interface similar to iOS Reminders / Tasks:

| Component         | Description                     |
| ----------------- | ------------------------------- |
| Input field        | User types a product name       |
| "Add" button       | Adds item to the shopping list  |
| Item list          | Displays all added items        |
| "Search" button    | Triggers Agent workflow         |
| Results area       | Shows Agent-fetched results     |

**Input data structure:**

```json
{
  "items": [
    { "name": "protein powder" },
    { "name": "blueberries" }
  ]
}
```

---

#### 2. AI Agent Workflow (Core)

##### Step 1 — Auto Classification (Agent)

The Agent analyzes each item and determines:

- **Product type**: Food / Electronics / Home / Second-hand / Local Service
- **Use case inference**: Fitness / Cooking / Gifting / Renovation

**Output:**

```json
{
  "category": "Health & Nutrition",
  "intent": "Gym supplement"
}
```

---

##### Step 2 — Auto Platform Selection (Agent Decision)

The Agent selects the **2 best platforms** based on:

- Product category
- Whether it's easily available offline
- Whether second-hand is appropriate
- Delivery urgency

**Platform mapping logic:**

| Product Type       | Recommended Platforms            |
| ------------------ | -------------------------------- |
| Food               | Amazon + Walmart                 |
| Electronics        | Amazon + BestBuy                 |
| Used Electronics   | eBay + Facebook Marketplace      |
| Asian Groceries    | Weee + Amazon                    |

**Output:**

```json
{
  "platforms": ["Amazon", "Walmart"]
}
```

---

##### Step 3 — API / Scraper Invocation (Agent Execution)

The Agent calls:

- Amazon API
- Walmart API
- Or controlled web scrapers

**Data fetched per product:**

| Field              | Description                      |
| ------------------ | -------------------------------- |
| Price              | Current listing price            |
| Stock status       | In stock / Out of stock          |
| Estimated delivery | Arrival date                     |
| Product image      | Thumbnail URL                    |
| Purchase link      | Direct link to product page      |

---

##### Step 4 — Structured Response to Frontend

**Unified output format:**

```json
{
  "item": "protein powder",
  "results": [
    {
      "platform": "Amazon",
      "price": "$29.99",
      "delivery": "Arrives Tomorrow",
      "image": "https://example.com/image.jpg",
      "link": "https://example.com/product"
    },
    {
      "platform": "Walmart",
      "price": "$27.49",
      "delivery": "Arrives in 2 days",
      "image": "https://example.com/image2.jpg",
      "link": "https://example.com/product2"
    }
  ]
}
```

The frontend only renders this data. No processing, no filtering, no logic.

---

### Out of Scope for MVP

| Feature                          | Target Version |
| -------------------------------- | -------------- |
| Auto-checkout / ordering         | v1+            |
| Payment info storage             | v1+            |
| User preference learning         | v1+            |
| Offline route recommendations    | v1+            |

---

### MVP Success Metrics

| Metric                           | Target                          |
| -------------------------------- | ------------------------------- |
| Daily searches per user          | < 20                            |
| Response time                    | < 10 seconds                    |
| One-click purchase redirect      | Supported                       |

---

---

## Document 2: Final Vision — Shopping AI Operating System

### Vision

**Become the user's Shopping Operating System.**

---

### iOS Widget

Users can:

- Input products directly from the home screen widget
- Tap "Search"
- Receive AI-powered smart follow-up questions via popup

---

### Smart Inquiry Mechanism (Agent-Guided Dialogue)

When the user triggers a search, the Agent evaluates:

> Does this query need clarification?

**Example:**

User input:

```
"jacket"
```

Agent follow-up questions:

- Daily wear or outdoor sports?
- Color preference?
- Budget range?
- Urgently needed?

**Agent generates refined intent:**

```json
{
  "intent": "Winter casual",
  "budget": "100-200",
  "color_preference": "Black"
}
```

---

### Preference Learning System

The Agent tracks and learns from:

| Signal              | Description                          |
| ------------------- | ------------------------------------ |
| Clicked products    | Which items the user taps on         |
| Purchase history    | What was actually bought             |
| Dwell time          | How long spent on each listing       |
| Color choices       | Recurring color selections           |
| Style keywords      | Extracted style descriptors          |
| Brand affinity      | Frequently chosen brands             |
| Price range         | Typical spending bracket             |

**User vector model:**

```json
{
  "color_preference": ["black", "grey"],
  "style": "minimalist",
  "budget_range": "mid-tier",
  "delivery_preference": "fast"
}
```

Future recommendations are prioritized by matching against this vector.

---

### One-Click Purchase System

Users can authorize platform accounts:

- Amazon OAuth
- Walmart OAuth
- eBay OAuth

**Agent capabilities:**

- Auto-add to cart
- Auto-place order
- Aggregate shipping timelines
- Summarize total cost

**Output example:**

```
All items ordered. Estimated arrival:
  - 2 items: tomorrow
  - 1 item: Friday
```

---

### Offline Mode

The Agent determines when offline/local shopping is better:

- Product is cheaper locally
- Local inventory is sufficient

**Provides:**

| Info                  | Description                     |
| --------------------- | ------------------------------- |
| Nearest store         | Name and address                |
| Real-time stock       | Availability at that location   |
| Driving directions    | Route from user's location      |
| Estimated trip time   | Total time including shopping   |

---

### Second-Hand Platform Integration

The Agent evaluates:

- Is this product suitable for buying used?
- Is there a significant price advantage?

**Platforms searched:**

- eBay
- Facebook Marketplace
- Xianyu API (future)

---

### Full Architecture

```
Frontend (Input + Display)
       │
       ▼
AI Agent Core (Decision + Execution)
       │
       ├── Classification Model
       │
       ├── Platform Selection Model
       │
       ├── API Call Module
       │
       ├── User Preference Database
       │
       └── Order Execution System
```

---

### Product Positioning

This is **not** a shopping list app.

This is:

- **A Personal Consumption Agent** — makes purchasing decisions on your behalf
- **A Shopping OS** — orchestrates the entire buying lifecycle
- **A Preference Learning System** — gets smarter with every interaction

Three core capabilities:

| Capability                  | Description                                      |
| --------------------------- | ------------------------------------------------ |
| Consumption Decision Agent  | Recommends what to buy, where, and when          |
| Auto-Execution Agent        | Handles cart, checkout, and order tracking        |
| Personal Preference Engine  | Learns taste, budget, and style over time         |

> This is one dimension above a typical price-comparison tool.

---

## Implementation Status

### v0.1 MVP (Completed)

- [x] FastAPI backend with Agent pipeline
- [x] GPT-powered item classification (with demo fallback)
- [x] GPT-powered platform selection (with demo fallback)
- [x] Mock product search across 6 platforms
- [x] iOS Reminders-style frontend
- [x] Structured JSON API (`POST /api/search`)
- [x] Demo mode (works without API key)

### Next Steps

- [ ] Database schema design
- [ ] Replace mock data with real API integrations (Amazon, Walmart, etc.)
- [ ] Agent prompt templates refinement
- [ ] User authentication
- [ ] Commercialization path analysis

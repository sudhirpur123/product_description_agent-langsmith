# LangGraph + LangSmith Product Description Agent (FastAPI)

Modular FastAPI service converted from `Copy_of_Langgraph+Langsmith_Agents_2_Product_Description.ipynb`.

## Architecture

```
START
  └─► basic (generate_basic_description)
        ├─► features (add_features)         ─┐
        ├─► audience (identify_audience)     ├─► marketing (create_marketing_message)
        └─► seo (generate_seo_keywords)     ─┘         │
                                                       ▼
                                              final (polish_final_description)
                                                       │
                                                       ▼
                                            evaluate (evaluate_quality) ◄──┐
                                              ├── score >= threshold ─► END│
                                              └── score < threshold  ──────┼─► improve
```

## Project Structure

```
product_description_agent/
├── app/
│   ├── main.py              # FastAPI app & lifespan startup
│   ├── core/
│   │   ├── config.py        # Pydantic Settings (.env loader)
│   │   └── llm.py           # OpenRouter ChatOpenAI client & LangSmith setup
│   ├── schemas/
│   │   └── product.py       # Request / Response Pydantic models
│   ├── agent/
│   │   ├── state.py         # LangGraph ProductState TypedDict
│   │   ├── nodes.py         # Async LangGraph node functions
│   │   └── graph.py         # StateGraph wiring (parallel fan-out/fan-in + loop)
│   └── api/
│       └── routes.py        # FastAPI endpoints
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

## Setup

1. Open `.env` and add your API keys:
   ```dotenv
   OPENROUTER_API_KEY=sk-or-...
   LANGSMITH_API_KEY=lsv2_...   # optional
   ```

2. Run with Docker Compose:
   ```bash
   docker compose up --build
   ```

3. Or run locally with Python:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## Endpoints

- Interactive API docs (Swagger UI): `http://localhost:8000/docs`
- Health check: `GET http://localhost:8000/health`
- Workflow Mermaid graph: `GET http://localhost:8000/api/v1/workflow/mermaid`
- Generate product description: `POST http://localhost:8000/api/v1/product-description`

### Example Request

```bash
curl -X POST http://localhost:8000/api/v1/product-description \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Smart Water Bottle"}'
```

# Implementation Plan - ArenalAI

ArenalAI is an enterprise-grade sports analytics and AI intelligence platform. This plan details the implementation of a clean-architecture backend in FastAPI, a robust React-Vite-TypeScript frontend, a multi-agent system powered by LangGraph, a RAG pipeline for sports facts/rules, a SQL Agent, and modular adapters for real-time sports data feeds.

To ensure the application is reliable and testable in all environments, the system will support PostgreSQL and Redis when available, but automatically fallback to SQLite and an in-memory mock Redis queue if those services are not active.

---

## Architecture Design

We will adopt **Clean Architecture** to decouple the core business logic from outer concerns (APIs, databases, and third-party data providers).

```
                      ┌─────────────────────────┐
                      │    API Layer (FastAPI)  │
                      └────────────┬────────────┘
                                   │ (Uses DTOs/Schemas)
                                   ▼
                      ┌─────────────────────────┐
                      │    Service Layer        │◄───────┐
                      └────────────┬────────────┘        │ (Orchestrates Agents)
                                   │                     │
                     ┌─────────────┴─────────────┐       │
                     ▼                           ▼       │
        ┌─────────────────────────┐ ┌─────────────────────────┐
        │  Repositories (Data DB) │ │ LangGraph Agents & RAG  │
        └─────────────────────────┘ └─────────────────────────┘
```

---

## Proposed Folder Structure

### Backend (`backend/`)
```
backend/
├── alembic/                 # Database migration scripts
├── app/
│   ├── api/                 # API controllers (FastAPI routers)
│   │   ├── v1/
│   │   │   ├── auth.py      # JWT authentication and user endpoints
│   │   │   ├── players.py   # Player profiles and stats
│   │   │   ├── teams.py     # Team profiles and details
│   │   │   ├── matches.py   # Matches, live score endpoints
│   │   │   ├── predictions.py # AI match prediction endpoints
│   │   │   ├── analytics.py # Historical and comparison charts
│   │   │   ├── chat.py      # AI multi-agent chat streaming
│   │   │   ├── news.py      # News aggregation and intelligence
│   │   │   ├── admin.py     # Admin tools and logs
│   │   │   └── websocket.py # WebSocket connections for live scores
│   │   └── deps.py          # Dependency injection helpers
│   ├── core/                # Core configurations and utilities
│   │   ├── config.py        # System configuration settings
│   │   ├── security.py      # Password hashing, JWT creation/validation
│   │   ├── database.py      # Sessionmaker and connection pools
│   │   └── middleware.py    # Logging, tracing, and rate limiting
│   ├── models/              # SQLAlchemy Database Models
│   │   ├── base.py
│   │   ├── user.py
│   │   ├── player.py
│   │   ├── team.py
│   │   ├── match.py
│   │   ├── prediction.py
│   │   └── news.py
│   ├── schemas/             # Pydantic schemas (DTOs)
│   │   ├── auth.py
│   │   ├── player.py
│   │   ├── team.py
│   │   ├── match.py
│   │   ├── prediction.py
│   │   ├── news.py
│   │   └── chat.py
│   ├── repositories/        # Repository pattern for database abstraction
│   │   ├── base.py
│   │   ├── user.py
│   │   ├── player.py
│   │   ├── team.py
│   │   ├── match.py
│   │   ├── prediction.py
│   │   └── news.py
│   ├── services/            # Business logic
│   │   ├── auth.py
│   │   ├── sports/          # Sports API adapters
│   │   │   ├── base.py      # Abstract base adapter interface
│   │   │   ├── cricbuzz.py  # Cricbuzz API adapter
│   │   │   ├── espn.py      # ESPN API adapter
│   │   │   ├── football.py  # API-Football adapter
│   │   │   ├── sportmonks.py # SportMonks adapter
│   │   │   └── factory.py   # Adapter factory
│   │   ├── chat.py          # Coordinator for agent execution
│   │   ├── prediction.py    # Rule-based + statistical predictions
│   │   ├── news.py          # News filtering and clustering logic
│   │   └── rag.py           # RAG ingestion and retrieval
│   ├── agents/              # LangGraph Agents
│   │   ├── state.py         # Graph state definitions
│   │   ├── coordinator.py   # LangGraph supervisor node
│   │   ├── stats.py         # Specialist for database metrics & query translation
│   │   ├── prediction.py    # Specialist for predictive outcomes
│   │   ├── news.py          # Specialist for retrieving sports current events
│   │   ├── search.py        # Specialist for web search fallback
│   │   ├── rag.py           # Specialist for RAG rules and backgrounds
│   │   └── graph.py         # Graph construction and compilation
│   ├── database/            # Database initialization and seeding
│   │   ├── base.py          # Import all models for Alembic auto-generation
│   │   ├── session.py
│   │   └── seed.py          # Mock database seeding for demo deployment
│   └── tasks/               # Background task queues (Celery)
│       ├── celery_app.py
│       └── tasks.py         # Syncing scores, summarization, indexing RAG
│   ├── main.py              # Application entry point
│   ├── requirements.txt     # Python packages
│   └── Dockerfile
├── docker-compose.yml
```

### Frontend (`frontend/`)
```
frontend/
├── public/
├── src/
│   ├── assets/              # Static styling assets, logos
│   ├── components/          # Reusable presentation and layout components
│   │   ├── ui/              # Buttons, inputs, modals, alerts (Premium glassmorphic)
│   │   ├── ChatWindow.tsx   # Streaming AI chatbot Interface
│   │   ├── RadarChart.tsx   # Sports stats visualization
│   │   ├── MomentumChart.tsx # In-match momentum chart
│   │   └── LiveScoreCard.tsx # Real-time score indicator
│   ├── context/             # React authentication and theme context
│   ├── hooks/               # Custom API hooks
│   ├── pages/               # Top-level routable pages
│   │   ├── Dashboard.tsx    # Combined overview dashboard
│   │   ├── Players.tsx      # Player profiles, comparison, radar charts
│   │   ├── Teams.tsx        # Team analytics, Win/Loss ratios
│   │   ├── Predictions.tsx  # Match forecasting engine page
│   │   ├── News.tsx         # Summarized news list & event groupings
│   │   ├── Admin.tsx        # Saved search management & rate metrics
│   │   └── Auth.tsx         # Modern login / sign-up screens
│   ├── services/            # Axios API wrappers & WebSocket consumers
│   │   ├── api.ts
│   │   └── websocket.ts
│   ├── App.tsx
│   ├── index.css            # Base Tailwind and theme setup
│   └── main.tsx
├── tailwind.config.js
├── tsconfig.json
├── vite.config.ts
└── package.json
```

---

## Component Details & Database Schema

We will use **SQLAlchemy 2.0** with async database sessions. Below is the relational model design:

```mermaid
erDiagram
    USER {
        uuid id PK
        string email UK
        string hashed_password
        string role "admin/user"
        datetime created_at
    }
    PLAYER {
        uuid id PK
        string name
        string sport "cricket/football"
        string country
        string position
        jsonb career_stats
        jsonb recent_form
        string strengths
        string weaknesses
        string ai_summary
    }
    TEAM {
        uuid id PK
        string name
        string sport
        string country
        jsonb statistics
        string ai_insights
    }
    MATCH {
        uuid id PK
        uuid home_team_id FK
        uuid away_team_id FK
        string sport
        datetime match_time
        string status "upcoming/live/completed"
        string score
        jsonb momentum_data
        float win_probability
    }
    PREDICTION {
        uuid id PK
        uuid match_id FK
        string winner_predicted
        string player_of_match
        float confidence_score
        string explanation
    }
    NEWS {
        uuid id PK
        string title
        string content
        string summary
        string source
        string url
        string duplicate_group_id
        datetime published_at
        boolean is_important
    }
    SAVED_SEARCH {
        uuid id PK
        uuid user_id FK
        string query
        datetime created_at
    }

    USER ||--o{ SAVED_SEARCH : executes
    MATCH ||--o{ PREDICTION : forecasts
    TEAM ||--o{ MATCH : plays_as_home
    TEAM ||--o{ MATCH : plays_as_away
```

---

## AI Orchestration Flow (LangGraph)

LangGraph will coordinate multi-agent queries via a router-supervisor pattern.

```mermaid
graph TD
    UserQuery[User Input Prompt] --> Coordinator[Coordinator Agent]
    
    Coordinator -->|Route Query| StatsAgent[Stats Agent]
    Coordinator -->|Route Query| PredictionAgent[Prediction Agent]
    Coordinator -->|Route Query| NewsAgent[News Agent]
    Coordinator -->|Route Query| RAGAgent[RAG Agent]
    Coordinator -->|Route Query| SearchAgent[Search Agent]
    
    StatsAgent -->|Query Translation & DB Execution| SQLAgent[SQL Agent/DB Repos]
    SQLAgent --> StatsAgent
    
    RAGAgent -->|Query Vector Database| FAISS[FAISS Vector Store]
    FAISS --> RAGAgent
    
    SearchAgent -->|External Web Search| Google/DDG[Search APIs/Mock Engine]
    Google/DDG --> SearchAgent
    
    StatsAgent --> Coordinator
    PredictionAgent --> Coordinator
    NewsAgent --> Coordinator
    RAGAgent --> Coordinator
    SearchAgent --> Coordinator
    
    Coordinator --> CompiledResponse[Formatted Markdown + Streaming Output]
```

### Specialist Agent Responsibilities:
1. **Coordinator Agent**: Parsers user inputs, decides the routing plan, dispatches sub-tasks to specialists, and aggregates findings.
2. **Stats Agent**: Interface to SQL queries. Translates "Who scored the most runs in IPL?" into structured SQL, or queries the database repository.
3. **Prediction Agent**: Interacts with the mathematical model to explain probabilities for upcoming matches.
4. **News Agent**: Fetches and digests aggregated news.
5. **RAG Agent**: Retrieves rule details, grounds, and biographies from vector embeddings (Sentence Transformers).
6. **Search Agent**: Falls back to external queries for extremely recent stats.

---

## Implementation Phases

### Phase 1: Core Foundation & Database (Backend Setup)
- Set up Virtual Environment.
- Create configuration framework (`core/config.py`), database engines (`database/session.py`), and model definitions.
- Write a flexible seed script (`database/seed.py`) to inject comprehensive cricket (IPL) and football (Premier League) data.
- Integrate Alembic migrations.

### Phase 2: REST API Service Layers
- Establish JWT credentials and permission schemes.
- Implement User Repositories and AuthService.
- Code Player, Team, Match, and Prediction services.
- Add Sports Adapter pattern supporting Cricbuzz, ESPN, API-Football, and SportMonks (including test mocks).
- Build FastAPI routes with interactive Swagger documentation.

### Phase 3: Background Jobs, Caching & Live Updates
- Configure Celery tasks for updating live scores and clustering news articles.
- Add Redis-based caching to API endpoints.
- Develop WebSocket controllers to stream live scoreboards to the client interface.

### Phase 4: LangGraph & RAG Intelligence App
- Code the vector indexing pipeline using Sentence Transformers and FAISS.
- Set up LangGraph agent pipelines: Coordinator, Stats (SQL Agent), RAG, and Web Search nodes.
- Implement a mock LLM connector fallback to guarantee offline testing behaves correctly when API keys are absent, alongside official OpenAI compatibility.

### Phase 5: Front-end Interface
- Set up Vite + TS React SPA.
- Create dashboard viewports, radar player profiles, and win probability indicators.
- Connect to streaming chat APIs and live-score WebSockets.
- Optimize styled presentation with cohesive dark glassmorphism.

### Phase 6: Testing & QA Verification
- Write Pytest validation tests for core models, JWT filters, API status checks, and Agent routing logic.
- Verify container execution inside `docker-compose.yml`.

---

## Verification Plan

### Automated Tests
We will execute unit and integration tests using pytest:
- `pytest tests/unit/` (Auth logic, Sports Adapters, DB schema constraints)
- `pytest tests/api/` (Endpoint request-response contracts, JWT authentication filters)
- `pytest tests/agents/` (LangGraph state propagation, router logic, Mock LLM fallback triggers)

### Manual Verification
- Start development servers and navigate the Swagger UI (`http://localhost:8000/docs`).
- Open the React app in a browser subagent (`http://localhost:5173`) to confirm rendering of Charts, Chat stream, and Match dashboard.

# Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Browser (Client)                        │
│               HTTPS requests with IAM authentication            │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Google Cloud Run                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                  FastAPI Web Application                   │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │ │
│  │  │   Routes     │  │   Services   │  │   Adapters   │    │ │
│  │  │  (HTTP)      │→ │  (Business)  │→ │  (Engine)    │    │ │
│  │  │              │  │   Logic      │  │              │    │ │
│  │  └──────────────┘  └──────────────┘  └──────┬───────┘    │ │
│  │          ▲                                    │            │ │
│  │          │                                    ▼            │ │
│  │  ┌──────────────┐                    ┌──────────────┐    │ │
│  │  │  Templates   │                    │ Retirement   │    │ │
│  │  │  (Jinja2)    │                    │ Calculator   │    │ │
│  │  │              │                    │   Library    │    │ │
│  │  └──────────────┘                    └──────┬───────┘    │ │
│  └────────────────────────────────────────────┼────────────┘ │
└─────────────────────────────────────────────┼────────────────┘
                                              │
                                              ▼
                                    ┌──────────────────┐
                                    │   JSON Data      │
                                    │   (users.json)   │
                                    └──────────────────┘
```

## Layer Responsibilities

### 1. Routes Layer (`app/routes/`)
- **Purpose**: HTTP request/response handling
- **Responsibilities**:
  - URL routing and endpoint definition
  - Request parsing and validation
  - Response formatting (HTML rendering)
  - HTTP status codes and error responses
- **Dependencies**: Services layer only
- **Files**: `home.py`, `projections.py`

### 2. Services Layer (`app/services/`)
- **Purpose**: Business logic and orchestration
- **Responsibilities**:
  - Coordinate multiple adapter calls
  - Apply business rules and validation
  - Transform data for presentation
  - Handle errors and logging
- **Dependencies**: Adapters layer only
- **Files**: `projection_service.py`

### 3. Adapters Layer (`app/adapters/`)
- **Purpose**: Interface with external libraries
- **Responsibilities**:
  - Translate between web app and calculator data models
  - Insulate app from engine API changes
  - Handle library-specific exceptions
  - Provide consistent interface to services
- **Dependencies**: Retirement calculator library
- **Files**: `retirement_adapter.py`

### 4. Retirement Calculator Library
- **Purpose**: Pure calculation engine
- **Responsibilities**:
  - 401k/IRA projection calculations
  - Phase-based allocation logic
  - Growth and withdrawal modeling
  - Data access (JSON files)
- **Dependencies**: None from web app
- **Location**: Separate repository at `../retirement-calculator`

## Design Principles

### Separation of Concerns
Each layer has a single, well-defined purpose. Web concerns (HTTP, templates) never reach the calculation engine, and calculation logic never depends on web frameworks.

### Dependency Direction
Dependencies flow in one direction:

```
Routes → Services → Adapters → Calculator → Data
```

Higher layers depend on lower layers, but never the reverse.

### Adapter Pattern
The adapter layer provides a stable interface to the calculation engine, allowing either side to evolve independently:

- **Web app changes** (new UI, different framework) → Routes and services change, adapters stay the same
- **Calculator changes** (new API, different return format) → Only adapters need updating

### Service Layer Benefits
The service layer prevents routes from becoming bloated with business logic:

- **Thin routes**: Just parse requests and return responses
- **Fat services**: Handle orchestration, validation, error handling
- **Testability**: Business logic can be tested without HTTP

## Data Flow - User Projection Example

1. **User clicks "Calculate" button** → Browser sends POST to `/projections/user/Steven`

2. **Route handler** (`projections.py`):
   - Extracts form data (post_retirement_years, include_ira)
   - Calls `projection_service.calculate_full_projection()`
   - Returns rendered HTML template with results

3. **Service layer** (`projection_service.py`):
   - Validates inputs
   - Calls adapter for 401k projection
   - Optionally calls adapter for IRA projection
   - Calls adapter to format display data
   - Builds summary statistics
   - Returns structured result dictionary

4. **Adapter layer** (`retirement_adapter.py`):
   - Translates web app parameters to calculator format
   - Calls `retirement_401k_full_plan()` from library
   - Calls `retirement_ira_full_plan()` from library
   - Calls `prepare_unified_display_data()` from library
   - Converts DataFrame to list of dicts for templates
   - Returns data in web-friendly format

5. **Calculator library** (`lib/`):
   - Loads user data from JSON
   - Runs phase-based projections
   - Applies growth rates and rebalancing
   - Calculates withdrawals with inflation
   - Returns pandas DataFrames

6. **Template rendering** (`projection_result.html`):
   - Receives result dictionary from route
   - Loops through projection data
   - Formats currency and numbers
   - Displays table with year-by-year breakdown

## Security Architecture

### Authentication & Authorization
- **Phase 1 (Current)**: Google Cloud Run IAM
  - Users authenticate via Google accounts
  - IAM policies control who can invoke service
  - No application-level authentication needed
  
- **Phase 2 (Future)**: Email-based authentication
  - Check user email against allowed domains
  - Session-based authentication
  - User-specific data access

### Transport Security
- **HTTPS**: Automatic with Cloud Run
- **CORS**: Restricted to dashboard origin
- **Security Headers**: Added via middleware

### Data Security
- **Secrets**: Stored in Google Secret Manager
- **Environment Variables**: Never committed to git
- **User Data**: Read-only access from JSON files
- **No database** (Phase 1): Eliminates SQL injection risks

### Network Security
- **Cloud Run**: Private by default, public via IAM
- **VPC**: Can be connected for database access (Phase 2)
- **Cloud Armor**: Can add WAF/DDoS protection if needed

## Scalability

### Current Architecture (Phase 1)
- **Stateless**: No session storage, scales horizontally
- **Read-only**: No write operations, no data consistency issues
- **Lightweight**: Minimal memory footprint
- **Auto-scaling**: Cloud Run scales 0→N based on traffic

### Typical Resource Usage
- **Cold start**: ~2-3 seconds
- **Warm request**: ~100-300ms
- **Memory**: ~150MB per instance
- **CPU**: ~0.1 CPU per request

### Scaling Limits
- **Cloud Run**: Up to 1000 concurrent instances per service
- **Current bottleneck**: Calculation complexity (not I/O)
- **Family use**: Single instance handles dozens of concurrent users

## Evolution Path

### Phase 1: Server-Rendered HTML (Current)
- Jinja2 templates
- Simple forms and tables
- No JavaScript required
- IAM-based access control

**Pros**: Simple, secure, easy to deploy
**Cons**: Limited interactivity, full page reloads

### Phase 2: Enhanced Interactivity
- Add Chart.js/Plotly for visualizations
- Client-side data formatting
- Progressive enhancement (works without JS)
- Export to PDF/CSV

**Changes**: Add static JavaScript, new routes for data APIs

### Phase 3: SPA with React/Next.js
- Separate frontend repository
- REST API backend (FastAPI)
- Client-side routing
- Rich interactions and animations

**Changes**: 
- Backend becomes pure API (JSON responses)
- Frontend deployed separately (Vercel/Netlify)
- CORS configuration needed

### Phase 4: Multi-User Database
- PostgreSQL for user preferences
- User registration and profiles
- Saved scenarios and comparisons
- Role-based access control

**Changes**:
- Add database layer
- User model and authentication
- Data migration from JSON files
- Cloud SQL or managed PostgreSQL

## File Organization

```
family-dashboard/
├── app/
│   ├── __init__.py              # Package initialization
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                # Settings management
│   ├── routes/                  # HTTP endpoints
│   │   ├── __init__.py
│   │   ├── home.py              # Home and navigation
│   │   └── projections.py       # Projection calculations
│   ├── services/                # Business logic
│   │   ├── __init__.py
│   │   └── projection_service.py
│   ├── adapters/                # External library interfaces
│   │   ├── __init__.py
│   │   └── retirement_adapter.py
│   ├── templates/               # Jinja2 HTML templates
│   │   ├── base.html            # Base layout
│   │   ├── index.html           # Home page
│   │   ├── projection_form.html # User projection form
│   │   ├── custom_form.html     # Custom projection form
│   │   └── projection_result.html # Results display
│   └── static/                  # CSS, JS, images
│       └── css/
│           └── style.css        # Main stylesheet
├── Dockerfile                   # Container definition
├── .dockerignore
├── .env.example                 # Environment template
├── .gitignore
├── requirements.txt             # Python dependencies
├── pyproject.toml              # Project metadata
├── README.md                    # User documentation
├── DEPLOYMENT.md               # Deployment guide
├── ARCHITECTURE.md             # This file
└── deploy.sh                   # Deployment script
```

## Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework with automatic API docs
- **Uvicorn**: ASGI server for production deployment
- **Jinja2**: Template engine for HTML rendering
- **Pydantic**: Data validation and settings management

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Custom styles, no framework overhead
- **Minimal JavaScript**: Progressive enhancement only

### Deployment
- **Docker**: Containerization for consistent environments
- **Google Cloud Run**: Serverless container platform
- **GCR**: Google Container Registry for image storage

### Dependencies
- **retirement-calculator**: Internal library (editable install)
- **pandas**: Used by calculator for data manipulation
- **httpx**: HTTP client for health checks

## Testing Strategy (Future)

### Unit Tests
- Services: Test business logic in isolation
- Adapters: Test data translation
- Routes: Test request/response handling

### Integration Tests
- Full request cycle through all layers
- Template rendering with real data
- Error handling and validation

### End-to-End Tests
- Browser automation (Playwright/Selenium)
- User workflows (forms, navigation)
- Visual regression testing

## Monitoring & Observability (Future)

### Logging
- Structured JSON logs
- Request/response logging
- Error tracking with stack traces
- Performance logging (timing)

### Metrics
- Request latency (p50, p95, p99)
- Error rates by endpoint
- Memory and CPU usage
- Concurrent request count

### Alerting
- Error rate threshold exceeded
- Latency degradation
- Service downtime
- Budget exceeded

### Tools
- Google Cloud Logging
- Cloud Monitoring
- Custom dashboards
- Budget alerts

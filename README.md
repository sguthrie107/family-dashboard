# Family Financial Dashboard

Private web application for family financial planning and retirement projections.

## Architecture

```
Browser → FastAPI Web App → Adapter Layer → Retirement Calculator Engine → Data
```

**Separation of Concerns:**
- `app/routes/` - HTTP endpoints and request/response handling
- `app/services/` - Business logic and orchestration
- `app/adapters/` - Translation layer to retirement calculator
- `retirement-calculator/lib/` - Pure calculation engine (separate repo)

## Local Development

### Prerequisites
- Python 3.11+
- Access to `retirement-calculator` repository

### Setup

1. **Install retirement calculator as editable dependency:**
   ```bash
   cd ../retirement-calculator
   pip install -e .
   ```

2. **Install dashboard dependencies:**
   ```bash
   cd ../family-dashboard
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

4. **Run development server:**
   ```bash
   uvicorn app.main:app --reload --port 8080
   ```

5. **Access application:**
   Open http://localhost:8080

## Project Structure

```
family-dashboard/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration management
│   ├── adapters/               # Retirement calculator adapters
│   │   ├── __init__.py
│   │   └── retirement_adapter.py
│   ├── services/               # Business logic
│   │   ├── __init__.py
│   │   └── projection_service.py
│   ├── routes/                 # HTTP endpoints
│   │   ├── __init__.py
│   │   ├── home.py
│   │   └── projections.py
│   ├── templates/              # Jinja2 HTML templates
│   │   ├── base.html
│   │   ├── index.html
│   │   └── projection.html
│   └── static/                 # CSS, JS, images
│       └── css/
│           └── style.css
├── Dockerfile                  # Container configuration
├── .dockerignore
├── .env.example
├── .gitignore
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Deployment to Google Cloud Run

### Prerequisites
- Google Cloud account and project
- gcloud CLI installed and authenticated
- Docker installed locally

### Build and Deploy

1. **Build container:**
   ```bash
   docker build -t family-dashboard .
   ```

2. **Tag for Google Container Registry:**
   ```bash
   docker tag family-dashboard gcr.io/YOUR_PROJECT_ID/family-dashboard
   ```

3. **Push to GCR:**
   ```bash
   docker push gcr.io/YOUR_PROJECT_ID/family-dashboard
   ```

4. **Deploy to Cloud Run:**
   ```bash
   gcloud run deploy family-dashboard \
     --image gcr.io/YOUR_PROJECT_ID/family-dashboard \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars SECRET_KEY=your-secret-key
   ```

5. **Restrict access (recommended):**
   ```bash
   # Remove public access
   gcloud run services remove-iam-policy-binding family-dashboard \
     --region=us-central1 \
     --member="allUsers" \
     --role="roles/run.invoker"
   
   # Add specific users
   gcloud run services add-iam-policy-binding family-dashboard \
     --region=us-central1 \
     --member="user:alyssa@yourdomain.com" \
     --role="roles/run.invoker"
   ```

## Security

- **IAM Authentication**: Use Cloud Run IAM for access control
- **HTTPS**: Automatic with Cloud Run
- **Environment Variables**: Store secrets in Secret Manager
- **CORS**: Restricted to dashboard domain only
- **Input Validation**: All inputs validated via Pydantic models

## Evolution Roadmap

**Phase 1 (Current)**: Server-rendered HTML with Jinja2
- Basic projection forms and results display
- IAM-based authentication
- Read-only data access

**Phase 2**: Interactive charts and export
- Chart.js/Plotly integration
- PDF export functionality
- Enhanced data visualization

**Phase 3**: Multi-user with database
- PostgreSQL for user preferences
- User registration and profiles
- Saved scenarios and comparisons

## Development Principles

1. **Never modify retirement-calculator engine** - Web concerns stay in dashboard
2. **Adapter pattern** - Insulate from engine API changes
3. **Service layer owns logic** - Keep routes thin
4. **Security by default** - IAM first, add authentication later
5. **Progressive enhancement** - Start simple, add complexity as needed

# Quick Start Guide

Get the Family Financial Dashboard running in 5 minutes.

## Prerequisites

- Python 3.11 or higher
- Access to the `retirement-calculator` repository
- (Optional) Docker for containerized deployment

## Local Development Setup

### Windows (PowerShell)

```powershell
# 1. Navigate to family-dashboard
cd C:\Users\alyss\repos\family-dashboard

# 2. Run automated setup
.\setup.ps1

# 3. Start the server
uvicorn app.main:app --reload --port 8080

# 4. Open browser
start http://localhost:8080
```

### Linux/Mac (Bash)

```bash
# 1. Navigate to family-dashboard
cd ~/repos/family-dashboard

# 2. Install retirement-calculator
cd ../retirement-calculator
pip install -e .
cd ../family-dashboard

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup environment
cp .env.example .env
# Generate secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"
# Add the generated key to .env as SECRET_KEY

# 5. Start the server
uvicorn app.main:app --reload --port 8080

# 6. Open browser to http://localhost:8080
```

## First Use

1. **Home Page**: See saved user profiles from `retirement-calculator/data/users.json`

2. **User Projection**:
   - Click on a saved user (Steven or Alyssa)
   - Set post-retirement years (default: 15)
   - Click "Calculate Projection"
   - View year-by-year breakdown with balance growth

3. **Custom Projection**:
   - Click "Start Custom Projection"
   - Fill in your details:
     - Name, age, retirement age
     - Salary and 401k balance
     - Contribution rates
     - Fund provider (Vanguard or Fidelity)
   - Click "Calculate Projection"
   - View results

## Troubleshooting

### Import Error: Cannot import from lib

**Problem**: `ImportError: cannot import name 'retirement_401k_full_plan'`

**Solution**: Install retirement-calculator as editable package:
```bash
cd ../retirement-calculator
pip install -e .
```

### Port Already in Use

**Problem**: `Address already in use`

**Solution**: Use a different port:
```bash
uvicorn app.main:app --reload --port 8081
```

### Missing Users

**Problem**: "No users configured"

**Solution**: Check that `../retirement-calculator/data/users.json` exists and has valid user data.

### Template Not Found

**Problem**: `TemplateNotFound: index.html`

**Solution**: Make sure you're running uvicorn from the `family-dashboard` directory:
```bash
cd family-dashboard
uvicorn app.main:app --reload --port 8080
```

## Development Workflow

### Making Changes

1. **Backend Changes** (routes, services, adapters):
   - Edit Python files
   - Server auto-reloads with `--reload` flag
   - Refresh browser to see changes

2. **Template Changes** (HTML):
   - Edit files in `app/templates/`
   - Jinja2 templates reload automatically
   - Just refresh browser

3. **Style Changes** (CSS):
   - Edit `app/static/css/style.css`
   - Hard refresh browser (Ctrl+Shift+R) to clear cache

### Testing Changes

```bash
# Test health endpoint
curl http://localhost:8080/health

# View logs in terminal where uvicorn is running
# Logs show requests, errors, and debug info
```

## Deployment to Cloud

See [DEPLOYMENT.md](DEPLOYMENT.md) for full Cloud Run deployment instructions.

Quick deploy:
```bash
# Edit deploy.sh with your project ID
nano deploy.sh

# Set secret key
export SECRET_KEY="your-generated-key"

# Deploy
chmod +x deploy.sh
./deploy.sh
```

## Next Steps

- **Customize**: Modify templates and styles to match your preferences
- **Add Users**: Edit `../retirement-calculator/data/users.json` to add family members
- **Deploy**: Follow [DEPLOYMENT.md](DEPLOYMENT.md) to deploy to Google Cloud Run
- **Secure**: Restrict access using IAM as shown in [DEPLOYMENT.md](DEPLOYMENT.md)

## Project Structure

```
family-dashboard/
├── app/                    # Application code
│   ├── routes/            # HTTP endpoints
│   ├── services/          # Business logic
│   ├── adapters/          # Calculator interface
│   ├── templates/         # HTML templates
│   └── static/            # CSS, JS, images
├── setup.ps1              # Windows setup script
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
├── README.md             # Main documentation
├── QUICKSTART.md         # This file
├── DEPLOYMENT.md         # Cloud deployment guide
└── ARCHITECTURE.md       # Technical architecture
```

## Getting Help

1. Check [README.md](README.md) for feature documentation
2. Review [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
3. See [DEPLOYMENT.md](DEPLOYMENT.md) for deployment issues
4. Check terminal logs for error messages

## Key URLs (Local Development)

- **Home**: http://localhost:8080
- **Health Check**: http://localhost:8080/health
- **Custom Projection**: http://localhost:8080/projections/custom
- **User Projection**: http://localhost:8080/projections/user/[name]

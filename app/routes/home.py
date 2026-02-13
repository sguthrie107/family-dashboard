"""Home page routes."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import logging

from app.services.projection_service import projection_service

logger = logging.getLogger(__name__)

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    Home page with user selection and options.
    
    Displays available users and links to projection tools.
    """
    try:
        users = projection_service.get_user_list()
    except Exception as e:
        logger.error(f"Error loading users: {e}")
        users = []

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "title": "Family Financial Dashboard",
            "users": users,
        },
    )

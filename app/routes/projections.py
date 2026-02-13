"""Projection calculation routes."""

from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from typing import Optional
import logging

from app.services.projection_service import projection_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/projections", tags=["projections"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/user/{beneficiary}", response_class=HTMLResponse)
async def user_projection_form(request: Request, beneficiary: str):
    """
    Display projection form for a specific user.
    
    Args:
        beneficiary: Name of user from users.json
    """
    try:
        users = projection_service.get_user_list()
        user = next((u for u in users if u["name"] == beneficiary), None)
        
        if not user:
            raise HTTPException(status_code=404, detail=f"User '{beneficiary}' not found")

        return templates.TemplateResponse(
            "projection_form.html",
            {
                "request": request,
                "title": f"Projection for {beneficiary}",
                "user": user,
                "beneficiary": beneficiary,
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error loading projection form: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/user/{beneficiary}", response_class=HTMLResponse)
async def calculate_user_projection(
    request: Request,
    beneficiary: str,
    post_retirement_years: int = Form(15),
    include_ira: bool = Form(True),
):
    """
    Calculate and display projection for a stored user.
    
    Args:
        beneficiary: Name of user from users.json
        post_retirement_years: Years to project after retirement
        include_ira: Whether to include IRA projection
    """
    try:
        result = projection_service.calculate_full_projection(
            beneficiary=beneficiary,
            post_retirement_years=post_retirement_years,
            include_ira=include_ira,
        )

        return templates.TemplateResponse(
            "projection_result.html",
            {
                "request": request,
                "title": f"Projection Results - {beneficiary}",
                "result": result,
            },
        )

    except Exception as e:
        logger.error(f"Error calculating projection: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/custom", response_class=HTMLResponse)
async def custom_projection_form(request: Request):
    """Display custom projection form."""
    return templates.TemplateResponse(
        "custom_form.html",
        {
            "request": request,
            "title": "Custom Projection",
        },
    )


@router.post("/custom", response_class=HTMLResponse)
async def calculate_custom_projection(
    request: Request,
    name: str = Form(...),
    age: int = Form(...),
    salary: float = Form(...),
    contribution_pct: float = Form(...),
    match_pct: float = Form(...),
    salary_increase_pct: float = Form(3.0),
    retirement_age: int = Form(...),
    starting_balance: float = Form(0.0),
    fund_provider: str = Form("Vanguard"),
    post_retirement_years: int = Form(15),
    withdrawal_pct: float = Form(6.0),
):
    """
    Calculate and display custom projection.
    
    Note: Form percentages come in as whole numbers (e.g., 15 for 15%)
    and are converted to decimals (0.15) for calculation.
    """
    try:
        # Convert percentages from whole numbers to decimals
        result = projection_service.calculate_custom_projection(
            name=name,
            age=age,
            salary=salary,
            contribution_pct=contribution_pct / 100,
            match_pct=match_pct / 100,
            salary_increase_pct=salary_increase_pct / 100,
            retirement_age=retirement_age,
            starting_balance=starting_balance,
            fund_provider=fund_provider,
            post_retirement_years=post_retirement_years,
            withdrawal_pct=withdrawal_pct / 100,
        )

        return templates.TemplateResponse(
            "projection_result.html",
            {
                "request": request,
                "title": f"Projection Results - {name}",
                "result": result,
            },
        )

    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error calculating custom projection: {e}")
        raise HTTPException(status_code=500, detail=str(e))

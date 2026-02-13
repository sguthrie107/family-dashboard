"""Adapter layer for retirement calculator engine.

This module translates between the web application's data models and the
retirement calculator's API. It insulates the web app from changes to the
calculation engine.
"""

from typing import Dict, Any, List, Optional
import pandas as pd
from datetime import date

# Import from retirement calculator
# Assumes retirement-calculator is installed as editable package
try:
    from lib.plan_by_age import (
        retirement_401k_full_plan,
        retirement_401k_custom_plan,
    )
    from lib.ira import retirement_ira_full_plan
    from lib.display_utils import prepare_unified_display_data
    from lib.data_loader import load_json_file
    from lib.constants import DATA_FILES
except ImportError as e:
    raise ImportError(
        "Cannot import retirement calculator. "
        "Ensure retirement-calculator is installed as editable package: "
        "pip install -e ../retirement-calculator"
    ) from e


class RetirementCalculatorAdapter:
    """
    Adapter for retirement calculator engine.
    
    Handles all communication with the calculation library and translates
    data structures between web app and calculator formats.
    """

    def get_available_users(self) -> List[Dict[str, Any]]:
        """
        Get list of users configured in the system.
        
        Returns:
            List of user dictionaries with basic info
        """
        data = load_json_file(DATA_FILES["USERS"])
        users = []
        
        for user in data.get("users", []):
            users.append({
                "name": user.get("name"),
                "age": user.get("age"),
                "retirement_age": user.get("retirement_age"),
                "current_401k_balance": user.get("current_401k_balance"),
                "current_ira_balance": user.get("current_ira_balance", 0),
            })
        
        return users

    def calculate_401k_projection(
        self,
        beneficiary: str,
        post_retirement_years: int = 0,
        withdrawal_pct: Optional[float] = None,
    ) -> pd.DataFrame:
        """
        Calculate 401k projection for a stored user.
        
        Args:
            beneficiary: Name of user in users.json
            post_retirement_years: Years to project after retirement (default 0)
            withdrawal_pct: Override withdrawal rate (uses user setting if None)
            
        Returns:
            DataFrame with year-by-year projections
        """
        current_year = date.today().year
        
        return retirement_401k_full_plan(
            beneficiary=beneficiary,
            current_year=current_year,
            post_retirement_years=post_retirement_years,
            withdrawal_pct=withdrawal_pct,
        )

    def calculate_ira_projection(
        self,
        beneficiary: str,
        post_retirement_years: int = 0,
        withdrawal_pct: Optional[float] = None,
    ) -> pd.DataFrame:
        """
        Calculate IRA projection for a stored user.
        
        Args:
            beneficiary: Name of user in users.json
            post_retirement_years: Years to project after retirement (default 0)
            withdrawal_pct: Override withdrawal rate (uses user setting if None)
            
        Returns:
            DataFrame with year-by-year projections
        """
        current_year = date.today().year
        
        return retirement_ira_full_plan(
            beneficiary=beneficiary,
            current_year=current_year,
            post_retirement_years=post_retirement_years,
            withdrawal_pct=withdrawal_pct,
        )

    def calculate_custom_401k_projection(
        self,
        name: str,
        age: int,
        salary: float,
        contribution_pct: float,
        match_pct: float,
        salary_increase_pct: float,
        retirement_age: int,
        starting_balance: float = 0.0,
        fund_provider: str = "Vanguard",
        post_retirement_years: int = 0,
        withdrawal_pct: float = 0.06,
    ) -> pd.DataFrame:
        """
        Calculate 401k projection with custom parameters.
        
        Args:
            name: Display name
            age: Current age
            salary: Current annual salary
            contribution_pct: Employee contribution rate (decimal)
            match_pct: Employer match rate (decimal)
            salary_increase_pct: Annual salary growth rate (decimal)
            retirement_age: Target retirement age
            starting_balance: Current 401k balance (default 0)
            fund_provider: 'Vanguard' or 'Fidelity'
            post_retirement_years: Years to project after retirement (default 0)
            withdrawal_pct: Withdrawal rate in retirement (default 6%)
            
        Returns:
            DataFrame with year-by-year projections
        """
        current_year = date.today().year
        
        return retirement_401k_custom_plan(
            name=name,
            age=age,
            salary=salary,
            contribution_pct=contribution_pct,
            match_pct=match_pct,
            salary_increase_pct=salary_increase_pct,
            retirement_age=retirement_age,
            starting_balance=starting_balance,
            fund_provider=fund_provider,
            current_year=current_year,
            post_retirement_years=post_retirement_years,
            withdrawal_pct=withdrawal_pct,
        )

    def prepare_display_data(
        self,
        k401_df: pd.DataFrame,
        ira_df: Optional[pd.DataFrame] = None,
        current_year: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Prepare projection data for display in web UI.
        
        Merges 401k and IRA projections and formats for HTML table rendering.
        
        Args:
            k401_df: 401k projection DataFrame
            ira_df: Optional IRA projection DataFrame
            current_year: Current year for inflation calculations
            
        Returns:
            List of dictionaries suitable for template rendering
        """
        if current_year is None:
            current_year = date.today().year
        
        display_df = prepare_unified_display_data(
            k401_df=k401_df,
            ira_df=ira_df,
            current_year=current_year,
        )
        
        # Convert DataFrame to list of dicts for template
        return display_df.to_dict(orient="records")


# Global adapter instance
retirement_adapter = RetirementCalculatorAdapter()

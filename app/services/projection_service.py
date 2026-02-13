"""Projection service - Business logic for retirement projections.

This service layer sits between the HTTP routes and the calculator adapter.
It handles business rules, validation, and orchestration of calculations.
"""

from typing import Dict, Any, List, Optional
from datetime import date
import logging

from app.adapters.retirement_adapter import retirement_adapter

logger = logging.getLogger(__name__)


class ProjectionService:
    """
    Service for retirement projection calculations and data preparation.
    
    Orchestrates calls to the calculator adapter and applies business logic.
    """

    def __init__(self):
        self.adapter = retirement_adapter

    def get_user_list(self) -> List[Dict[str, Any]]:
        """
        Get list of available users for projection.
        
        Returns:
            List of user dictionaries
        """
        try:
            return self.adapter.get_available_users()
        except Exception as e:
            logger.error(f"Error fetching user list: {e}")
            raise

    def calculate_full_projection(
        self,
        beneficiary: str,
        post_retirement_years: int = 15,
        withdrawal_pct: Optional[float] = None,
        include_ira: bool = True,
    ) -> Dict[str, Any]:
        """
        Calculate complete retirement projection for a user.
        
        Args:
            beneficiary: User name
            post_retirement_years: Years to project after retirement (default 15)
            withdrawal_pct: Override withdrawal rate (uses user setting if None)
            include_ira: Whether to include IRA projection (default True)
            
        Returns:
            Dictionary with projection data and metadata
        """
        try:
            logger.info(
                f"Calculating projection for {beneficiary}, "
                f"post-retirement years: {post_retirement_years}"
            )

            # Calculate 401k projection
            k401_df = self.adapter.calculate_401k_projection(
                beneficiary=beneficiary,
                post_retirement_years=post_retirement_years,
                withdrawal_pct=withdrawal_pct,
            )

            # Calculate IRA projection if requested
            ira_df = None
            if include_ira:
                try:
                    ira_df = self.adapter.calculate_ira_projection(
                        beneficiary=beneficiary,
                        post_retirement_years=post_retirement_years,
                        withdrawal_pct=withdrawal_pct,
                    )
                except Exception as e:
                    logger.warning(f"IRA projection failed for {beneficiary}: {e}")

            # Prepare display data
            current_year = date.today().year
            display_data = self.adapter.prepare_display_data(
                k401_df=k401_df,
                ira_df=ira_df,
                current_year=current_year,
            )

            # Calculate summary statistics
            final_row = display_data[-1] if display_data else {}
            
            return {
                "beneficiary": beneficiary,
                "current_year": current_year,
                "post_retirement_years": post_retirement_years,
                "projection_data": display_data,
                "summary": {
                    "final_year": final_row.get("Year", "N/A"),
                    "final_age": final_row.get("Age", "N/A"),
                    "final_401k_balance": final_row.get("401k Balance", 0),
                    "final_ira_balance": final_row.get("IRA Balance", 0),
                    "final_total_balance": final_row.get("Total Balance", 0),
                    "total_rows": len(display_data),
                },
            }

        except Exception as e:
            logger.error(f"Error calculating projection for {beneficiary}: {e}")
            raise

    def calculate_custom_projection(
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
        post_retirement_years: int = 15,
        withdrawal_pct: float = 0.06,
    ) -> Dict[str, Any]:
        """
        Calculate retirement projection with custom parameters.
        
        Args:
            name: Display name
            age: Current age
            salary: Current annual salary
            contribution_pct: Employee contribution rate (as decimal, e.g., 0.15)
            match_pct: Employer match rate (as decimal, e.g., 0.05)
            salary_increase_pct: Annual salary growth rate (as decimal, e.g., 0.03)
            retirement_age: Target retirement age
            starting_balance: Current 401k balance
            fund_provider: 'Vanguard' or 'Fidelity'
            post_retirement_years: Years to project after retirement
            withdrawal_pct: Withdrawal rate in retirement (as decimal, e.g., 0.06)
            
        Returns:
            Dictionary with projection data and metadata
        """
        try:
            logger.info(f"Calculating custom projection for {name}")

            # Validate inputs
            if age >= retirement_age:
                raise ValueError("Current age must be less than retirement age")
            if age < 18 or age > 100:
                raise ValueError("Age must be between 18 and 100")
            if retirement_age < 50 or retirement_age > 100:
                raise ValueError("Retirement age must be between 50 and 100")
            if contribution_pct < 0 or contribution_pct > 1:
                raise ValueError("Contribution percentage must be between 0 and 1")

            # Calculate projection
            k401_df = self.adapter.calculate_custom_401k_projection(
                name=name,
                age=age,
                salary=salary,
                contribution_pct=contribution_pct,
                match_pct=match_pct,
                salary_increase_pct=salary_increase_pct,
                retirement_age=retirement_age,
                starting_balance=starting_balance,
                fund_provider=fund_provider,
                post_retirement_years=post_retirement_years,
                withdrawal_pct=withdrawal_pct,
            )

            # Prepare display data
            current_year = date.today().year
            display_data = self.adapter.prepare_display_data(
                k401_df=k401_df,
                ira_df=None,
                current_year=current_year,
            )

            # Calculate summary statistics
            final_row = display_data[-1] if display_data else {}

            return {
                "beneficiary": name,
                "current_year": current_year,
                "post_retirement_years": post_retirement_years,
                "projection_data": display_data,
                "summary": {
                    "final_year": final_row.get("Year", "N/A"),
                    "final_age": final_row.get("Age", "N/A"),
                    "final_401k_balance": final_row.get("401k Balance", 0),
                    "final_total_balance": final_row.get("Total Balance", 0),
                    "total_rows": len(display_data),
                },
            }

        except Exception as e:
            logger.error(f"Error calculating custom projection: {e}")
            raise


# Global service instance
projection_service = ProjectionService()

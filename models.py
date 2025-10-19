"""
Data models for the Stock Agent system.
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field, validator
from enum import Enum


class RiskLevel(str, Enum):
    """User risk tolerance levels."""
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"


class ExperienceLevel(str, Enum):
    """User investment experience levels."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class InvestmentGoal(str, Enum):
    """Investment goal types."""
    RETIREMENT = "retirement"
    WEALTH_BUILDING = "wealth_building"
    INCOME_GENERATION = "income_generation"
    CAPITAL_PRESERVATION = "capital_preservation"
    SPECULATION = "speculation"


class StockHolding(BaseModel):
    """Individual stock holding in portfolio."""
    symbol: str = Field(..., description="Stock ticker symbol")
    shares: float = Field(..., gt=0, description="Number of shares owned")
    purchase_price: float = Field(..., gt=0, description="Average purchase price per share")
    current_price: Optional[float] = Field(None, description="Current market price")
    sector: Optional[str] = Field(None, description="Stock sector/industry")
    
    @validator('symbol')
    def validate_symbol(cls, v):
        return v.upper().strip()


class PortfolioConstraints(BaseModel):
    """Investment constraints and preferences."""
    max_single_stock_weight: float = Field(0.1, ge=0, le=1, description="Maximum weight for any single stock")
    min_diversification_stocks: int = Field(5, ge=1, description="Minimum number of different stocks")
    max_sector_weight: float = Field(0.3, ge=0, le=1, description="Maximum weight for any single sector")
    exclude_sectors: List[str] = Field(default_factory=list, description="Sectors to avoid")
    exclude_stocks: List[str] = Field(default_factory=list, description="Stocks to avoid")
    max_portfolio_volatility: Optional[float] = Field(None, ge=0, description="Maximum acceptable portfolio volatility")


class UserProfile(BaseModel):
    """Complete user profile with investment preferences and constraints."""
    user_id: str = Field(..., description="Unique user identifier")
    name: str = Field(..., description="User's name")
    age: int = Field(..., ge=18, le=100, description="User's age")
    income: float = Field(..., gt=0, description="Annual income")
    risk_level: RiskLevel = Field(..., description="Risk tolerance level")
    experience_level: ExperienceLevel = Field(..., description="Investment experience")
    investment_goals: List[InvestmentGoal] = Field(..., description="Primary investment goals")
    time_horizon_years: int = Field(..., ge=1, le=50, description="Investment time horizon")
    portfolio_value: float = Field(..., gt=0, description="Total portfolio value")
    monthly_investment: float = Field(..., ge=0, description="Monthly investment amount")
    current_holdings: List[StockHolding] = Field(default_factory=list, description="Current stock holdings")
    constraints: PortfolioConstraints = Field(default_factory=PortfolioConstraints, description="Investment constraints")
    created_at: datetime = Field(default_factory=datetime.now, description="Profile creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    
    def calculate_portfolio_metrics(self) -> Dict[str, Any]:
        """Calculate basic portfolio metrics."""
        if not self.current_holdings:
            return {"total_value": 0, "num_holdings": 0, "sector_diversification": {}}
        
        total_value = sum(holding.shares * (holding.current_price or holding.purchase_price) 
                         for holding in self.current_holdings)
        
        sector_weights = {}
        for holding in self.current_holdings:
            if holding.sector:
                sector_weights[holding.sector] = sector_weights.get(holding.sector, 0) + \
                    (holding.shares * (holding.current_price or holding.purchase_price)) / total_value
        
        return {
            "total_value": total_value,
            "num_holdings": len(self.current_holdings),
            "sector_diversification": sector_weights,
            "largest_holding_weight": max(
                (holding.shares * (holding.current_price or holding.purchase_price)) / total_value
                for holding in self.current_holdings
            ) if self.current_holdings else 0
        }


class UserSentiment(BaseModel):
    """User sentiment and emotional state data."""
    user_id: str = Field(..., description="User identifier")
    timestamp: datetime = Field(default_factory=datetime.now, description="Sentiment capture time")
    market_sentiment: str = Field(..., description="User's current market sentiment (bullish/bearish/neutral)")
    confidence_level: float = Field(..., ge=0, le=1, description="Confidence in current market view")
    concerns: List[str] = Field(default_factory=list, description="Current investment concerns")
    goals_priority: Dict[str, float] = Field(default_factory=dict, description="Goal priority weights")
    risk_tolerance_change: Optional[float] = Field(None, ge=-1, le=1, description="Change in risk tolerance (-1 to 1)")
    notes: Optional[str] = Field(None, description="Additional user notes or thoughts")


class AnalysisResult(BaseModel):
    """Base class for analysis results."""
    timestamp: datetime = Field(default_factory=datetime.now)
    user_id: str = Field(..., description="User identifier")
    analysis_type: str = Field(..., description="Type of analysis performed")


class StatisticalAnalysis(AnalysisResult):
    """Statistical analysis results."""
    portfolio_volatility: float = Field(..., description="Portfolio volatility measure")
    sharpe_ratio: Optional[float] = Field(None, description="Risk-adjusted return ratio")
    diversification_ratio: float = Field(..., description="Portfolio diversification measure")
    sector_concentration: Dict[str, float] = Field(..., description="Sector concentration analysis")
    risk_metrics: Dict[str, float] = Field(..., description="Additional risk metrics")


class FundamentalAnalysis(AnalysisResult):
    """Fundamental analysis results."""
    stock_analyses: Dict[str, Dict[str, Any]] = Field(..., description="Individual stock fundamental metrics")
    portfolio_valuation: Dict[str, float] = Field(..., description="Portfolio-level valuation metrics")
    sector_analysis: Dict[str, Dict[str, Any]] = Field(..., description="Sector-level analysis")


class Recommendation(BaseModel):
    """Investment recommendation."""
    user_id: str = Field(..., description="User identifier")
    timestamp: datetime = Field(default_factory=datetime.now)
    recommendation_type: str = Field(..., description="Type of recommendation (buy/sell/hold/rebalance)")
    priority: str = Field(..., description="Priority level (high/medium/low)")
    reasoning: str = Field(..., description="Explanation for the recommendation")
    suggested_actions: List[Dict[str, Any]] = Field(..., description="Specific actions to take")
    expected_impact: str = Field(..., description="Expected impact on portfolio")
    risk_assessment: str = Field(..., description="Risk assessment for the recommendation")

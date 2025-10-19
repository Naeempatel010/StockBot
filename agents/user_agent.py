"""
UserAgent - Collects and manages structured user data for investment analysis.
Now includes memory bank integration for agent coordination.
"""
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

from models import (
    UserProfile, StockHolding, PortfolioConstraints, 
    RiskLevel, ExperienceLevel, InvestmentGoal
)
from config.config import USER_PROFILES_FILE
from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator, CoordinationRequestType
from agents.research_quality_controller import ResearchQualityController


class UserAgent:
    """
    Agent responsible for collecting and managing user profile data.
    Handles user onboarding, profile updates, and data validation.
    Now includes memory bank integration for agent coordination.
    """
    
    def __init__(self, data_file: Path = USER_PROFILES_FILE, memory_bank: MemoryBank = None, coordinator: AgentCoordinator = None, quality_controller: ResearchQualityController = None):
        self.data_file = data_file
        self.profiles: Dict[str, UserProfile] = {}
        self.memory_bank = memory_bank or MemoryBank()
        self.coordinator = coordinator or AgentCoordinator(self.memory_bank)
        self.quality_controller = quality_controller or ResearchQualityController(self.memory_bank, self.coordinator)
        self.agent_id = "user-agent"
        self._load_profiles()
        self._register_with_coordinator()
    
    def _register_with_coordinator(self) -> None:
        """Register this agent with the coordinator."""
        capabilities = [
            "user_profile_management",
            "portfolio_tracking", 
            "stock_holdings",
            "user_data"
        ]
        self.coordinator.register_agent(self.agent_id, capabilities, self._handle_coordination_request)
    
    def _handle_coordination_request(self, request) -> None:
        """Handle coordination requests from other agents."""
        try:
            if request.request_type == CoordinationRequestType.DATA_REQUEST:
                if "user_profile_management" in request.required_data or "user_data" in request.required_data:
                    # Provide user profile data
                    if request.user_id:
                        profile = self.get_user_profile(request.user_id)
                        if profile:
                            response_data = {
                                "user_profile": profile.dict(),
                                "portfolio_summary": self.get_portfolio_summary(request.user_id)
                            }
                            self.coordinator.respond_to_request(request.id, self.agent_id, response_data)
                        else:
                            self.coordinator.respond_to_request(request.id, self.agent_id, None, "User profile not found")
        except Exception as e:
            self.coordinator.respond_to_request(request.id, self.agent_id, None, str(e))
    
    def _load_profiles(self) -> None:
        """Load user profiles from JSON file."""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    for user_id, profile_data in data.items():
                        # Convert datetime strings back to datetime objects
                        profile_data['created_at'] = datetime.fromisoformat(profile_data['created_at'])
                        profile_data['updated_at'] = datetime.fromisoformat(profile_data['updated_at'])
                        
                        # Convert stock holdings
                        holdings = []
                        for holding_data in profile_data.get('current_holdings', []):
                            holdings.append(StockHolding(**holding_data))
                        profile_data['current_holdings'] = holdings
                        
                        # Convert constraints
                        if 'constraints' in profile_data:
                            profile_data['constraints'] = PortfolioConstraints(**profile_data['constraints'])
                        
                        self.profiles[user_id] = UserProfile(**profile_data)
            except (json.JSONDecodeError, KeyError, ValueError) as e:
                print(f"Error loading profiles: {e}")
                self.profiles = {}
    
    def _save_profiles(self) -> None:
        """Save user profiles to JSON file."""
        try:
            data = {}
            for user_id, profile in self.profiles.items():
                profile_dict = profile.dict()
                # Convert datetime objects to ISO strings
                profile_dict['created_at'] = profile.created_at.isoformat()
                profile_dict['updated_at'] = profile.updated_at.isoformat()
                data[user_id] = profile_dict
            
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving profiles: {e}")
    
    def create_user_profile(
        self,
        user_id: str,
        name: str,
        age: int,
        income: float,
        risk_level: str,
        experience_level: str,
        investment_goals: List[str],
        time_horizon_years: int,
        portfolio_value: float,
        monthly_investment: float,
        current_holdings: Optional[List[Dict[str, Any]]] = None,
        constraints: Optional[Dict[str, Any]] = None
    ) -> UserProfile:
        """
        Create a new user profile with validation.
        
        Args:
            user_id: Unique user identifier
            name: User's name
            age: User's age (18-100)
            income: Annual income
            risk_level: Risk tolerance (conservative/moderate/aggressive)
            experience_level: Investment experience (beginner/intermediate/advanced)
            investment_goals: List of investment goals
            time_horizon_years: Investment time horizon in years
            portfolio_value: Total portfolio value
            monthly_investment: Monthly investment amount
            current_holdings: Optional list of current stock holdings
            constraints: Optional portfolio constraints
            
        Returns:
            UserProfile: Created user profile
            
        Raises:
            ValueError: If validation fails
        """
        # Validate risk level
        try:
            risk_level_enum = RiskLevel(risk_level.lower())
        except ValueError:
            raise ValueError(f"Invalid risk level: {risk_level}. Must be one of: {[r.value for r in RiskLevel]}")
        
        # Validate experience level
        try:
            experience_level_enum = ExperienceLevel(experience_level.lower())
        except ValueError:
            raise ValueError(f"Invalid experience level: {experience_level}. Must be one of: {[e.value for e in ExperienceLevel]}")
        
        # Validate investment goals
        goal_enums = []
        for goal in investment_goals:
            try:
                goal_enums.append(InvestmentGoal(goal.lower()))
            except ValueError:
                raise ValueError(f"Invalid investment goal: {goal}. Must be one of: {[g.value for g in InvestmentGoal]}")
        
        # Convert holdings
        holdings = []
        if current_holdings:
            for holding_data in current_holdings:
                holdings.append(StockHolding(**holding_data))
        
        # Convert constraints
        constraints_obj = PortfolioConstraints()
        if constraints:
            constraints_obj = PortfolioConstraints(**constraints)
        
        # Create profile
        profile = UserProfile(
            user_id=user_id,
            name=name,
            age=age,
            income=income,
            risk_level=risk_level_enum,
            experience_level=experience_level_enum,
            investment_goals=goal_enums,
            time_horizon_years=time_horizon_years,
            portfolio_value=portfolio_value,
            monthly_investment=monthly_investment,
            current_holdings=holdings,
            constraints=constraints_obj
        )
        
        # Store profile
        self.profiles[user_id] = profile
        self._save_profiles()
        
        # Store in memory bank for other agents
        self.memory_bank.store_memory(
            agent_id=self.agent_id,
            memory_type=MemoryType.USER_PROFILE,
            user_id=user_id,
            title=f"User Profile: {profile.name}",
            content=profile.dict(),
            tags=["user_profile", profile.risk_level.value, profile.experience_level.value],
            priority=MemoryPriority.HIGH
        )
        
        # Share context with other agents
        self.coordinator.share_context(
            sharing_agent=self.agent_id,
            user_id=user_id,
            context_data={
                "profile_created": True,
                "profile_summary": {
                    "name": profile.name,
                    "risk_level": profile.risk_level.value,
                    "experience_level": profile.experience_level.value,
                    "investment_goals": [goal.value for goal in profile.investment_goals],
                    "portfolio_value": profile.portfolio_value
                }
            },
            memory_type=MemoryType.CONTEXT,
            priority=MemoryPriority.HIGH
        )
        
        # Assess quality of profile creation
        profile_output = {
            "user_id": user_id,
            "name": profile.name,
            "risk_level": profile.risk_level.value,
            "experience_level": profile.experience_level.value,
            "investment_goals": [goal.value for goal in profile.investment_goals],
            "portfolio_value": profile.portfolio_value,
            "monthly_investment": profile.monthly_investment,
            "time_horizon_years": profile.time_horizon_years
        }
        
        assessment = self.quality_controller.assess_output_quality(
            agent_id=self.agent_id,
            output_id=f"profile_{user_id}_{datetime.now().isoformat()}",
            output_type="user_profile",
            output_content=profile_output,
            user_id=user_id,
            context={"action": "profile_creation"}
        )
        
        return profile
    
    def get_user_profile(self, user_id: str) -> Optional[UserProfile]:
        """Get user profile by ID."""
        return self.profiles.get(user_id)
    
    def update_user_profile(self, user_id: str, **updates) -> Optional[UserProfile]:
        """
        Update user profile with new data.
        
        Args:
            user_id: User identifier
            **updates: Fields to update
            
        Returns:
            Updated UserProfile or None if user not found
        """
        if user_id not in self.profiles:
            return None
        
        profile = self.profiles[user_id]
        
        # Update fields
        for key, value in updates.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        
        # Update timestamp
        profile.updated_at = datetime.now()
        
        # Save changes
        self._save_profiles()
        
        return profile
    
    def add_stock_holding(
        self, 
        user_id: str, 
        symbol: str, 
        shares: float, 
        purchase_price: float,
        current_price: Optional[float] = None,
        sector: Optional[str] = None
    ) -> bool:
        """
        Add a stock holding to user's portfolio.
        
        Args:
            user_id: User identifier
            symbol: Stock ticker symbol
            shares: Number of shares
            purchase_price: Purchase price per share
            current_price: Current market price (optional)
            sector: Stock sector (optional)
            
        Returns:
            True if successful, False otherwise
        """
        if user_id not in self.profiles:
            return False
        
        try:
            holding = StockHolding(
                symbol=symbol,
                shares=shares,
                purchase_price=purchase_price,
                current_price=current_price,
                sector=sector
            )
            
            profile = self.profiles[user_id]
            profile.current_holdings.append(holding)
            profile.updated_at = datetime.now()
            
            self._save_profiles()
            return True
            
        except Exception as e:
            print(f"Error adding stock holding: {e}")
            return False
    
    def remove_stock_holding(self, user_id: str, symbol: str) -> bool:
        """
        Remove a stock holding from user's portfolio.
        
        Args:
            user_id: User identifier
            symbol: Stock ticker symbol to remove
            
        Returns:
            True if successful, False otherwise
        """
        if user_id not in self.profiles:
            return False
        
        profile = self.profiles[user_id]
        original_count = len(profile.current_holdings)
        
        # Remove holdings with matching symbol
        profile.current_holdings = [
            h for h in profile.current_holdings 
            if h.symbol.upper() != symbol.upper()
        ]
        
        if len(profile.current_holdings) < original_count:
            profile.updated_at = datetime.now()
            self._save_profiles()
            return True
        
        return False
    
    def get_portfolio_summary(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get portfolio summary with calculated metrics.
        
        Args:
            user_id: User identifier
            
        Returns:
            Portfolio summary dictionary or None if user not found
        """
        profile = self.get_user_profile(user_id)
        if not profile:
            return None
        
        metrics = profile.calculate_portfolio_metrics()
        
        return {
            "user_id": user_id,
            "name": profile.name,
            "portfolio_value": profile.portfolio_value,
            "risk_level": profile.risk_level.value,
            "experience_level": profile.experience_level.value,
            "investment_goals": [goal.value for goal in profile.investment_goals],
            "time_horizon_years": profile.time_horizon_years,
            "monthly_investment": profile.monthly_investment,
            "metrics": metrics,
            "constraints": profile.constraints.dict(),
            "last_updated": profile.updated_at.isoformat()
        }
    
    def list_all_users(self) -> List[str]:
        """Get list of all user IDs."""
        return list(self.profiles.keys())
    
    def delete_user_profile(self, user_id: str) -> bool:
        """
        Delete a user profile.
        
        Args:
            user_id: User identifier
            
        Returns:
            True if successful, False if user not found
        """
        if user_id in self.profiles:
            del self.profiles[user_id]
            self._save_profiles()
            return True
        return False
    
    def get_user_context_from_other_agents(self, user_id: str) -> Dict[str, Any]:
        """
        Get comprehensive user context from other agents.
        
        Args:
            user_id: User identifier
            
        Returns:
            Dictionary with context from all agents
        """
        return self.coordinator.get_user_context_from_agents(
            user_id=user_id,
            requesting_agent=self.agent_id,
            required_capabilities=["sentiment_analysis", "portfolio_analysis", "recommendations"]
        )
    
    def request_sentiment_analysis(self, user_id: str) -> str:
        """
        Request sentiment analysis for a user from the sentiment agent.
        
        Args:
            user_id: User identifier
            
        Returns:
            Request ID for tracking
        """
        return self.coordinator.request_coordination(
            requester_agent=self.agent_id,
            target_agent="sentiment-agent",
            request_type=CoordinationRequestType.SENTIMENT_REQUEST,
            user_id=user_id,
            title=f"Sentiment analysis for user {user_id}",
            description=f"Request sentiment analysis and insights for user {user_id}",
            required_data=["sentiment_analysis", "user_concerns"],
            priority=MemoryPriority.MEDIUM
        )
    
    def request_portfolio_analysis(self, user_id: str) -> str:
        """
        Request portfolio analysis for a user from the master agent.
        
        Args:
            user_id: User identifier
            
        Returns:
            Request ID for tracking
        """
        return self.coordinator.request_coordination(
            requester_agent=self.agent_id,
            target_agent="master-agent",
            request_type=CoordinationRequestType.ANALYSIS_REQUEST,
            user_id=user_id,
            title=f"Portfolio analysis for user {user_id}",
            description=f"Request comprehensive portfolio analysis for user {user_id}",
            required_data=["portfolio_analysis", "risk_assessment"],
            priority=MemoryPriority.HIGH
        )

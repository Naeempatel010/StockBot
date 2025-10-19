"""
MasterAgent - Central orchestrator for the Stock Agent system.
Coordinates between different agents and manages data flow.
Now includes memory bank integration for agent coordination.
"""
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

from agents.user_agent import UserAgent
from models import UserProfile, UserSentiment, AnalysisResult, Recommendation
from config.config import (
    USER_PROFILES_FILE, PORTFOLIO_DATA_FILE, SENTIMENT_DATA_FILE,
    DATA_DIR
)
from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator, CoordinationRequestType
from agents.research_quality_controller import ResearchQualityController


class MasterAgent:
    """
    Central brain of the Stock Agent system.
    Orchestrates data collection, analysis, and recommendations.
    Now includes memory bank integration for agent coordination.
    """
    
    def __init__(self, memory_bank: MemoryBank = None, coordinator: AgentCoordinator = None):
        self.memory_bank = memory_bank or MemoryBank()
        self.coordinator = coordinator or AgentCoordinator(self.memory_bank)
        self.quality_controller = ResearchQualityController(self.memory_bank, self.coordinator)
        self.agent_id = "master-agent"
        self.user_agent = UserAgent(memory_bank=self.memory_bank, coordinator=self.coordinator, quality_controller=self.quality_controller)
        self.analysis_results: Dict[str, List[AnalysisResult]] = {}
        self.recommendations: Dict[str, List[Recommendation]] = {}
        self._load_analysis_data()
        self._load_recommendations()
        self._register_with_coordinator()
    
    def _register_with_coordinator(self) -> None:
        """Register this agent with the coordinator."""
        capabilities = [
            "portfolio_analysis",
            "risk_assessment",
            "recommendations",
            "comprehensive_reports",
            "system_coordination"
        ]
        self.coordinator.register_agent(self.agent_id, capabilities, self._handle_coordination_request)
    
    def _handle_coordination_request(self, request) -> None:
        """Handle coordination requests from other agents."""
        try:
            if request.request_type == CoordinationRequestType.ANALYSIS_REQUEST:
                if request.user_id:
                    # Generate portfolio analysis
                    analysis = self.generate_basic_portfolio_analysis(request.user_id)
                    portfolio_summary = self.get_portfolio_summary(request.user_id)
                    
                    response_data = {
                        "portfolio_analysis": analysis,
                        "portfolio_summary": portfolio_summary,
                        "analysis_timestamp": analysis.get("timestamp")
                    }
                    self.coordinator.respond_to_request(request.id, self.agent_id, response_data)
        except Exception as e:
            self.coordinator.respond_to_request(request.id, self.agent_id, None, str(e))
    
    def _load_analysis_data(self) -> None:
        """Load analysis results from JSON file."""
        if PORTFOLIO_DATA_FILE.exists():
            try:
                with open(PORTFOLIO_DATA_FILE, 'r') as f:
                    data = json.load(f)
                    # Note: In a full implementation, we'd deserialize AnalysisResult objects
                    # For now, we'll store as raw data
                    self.analysis_results = data
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error loading analysis data: {e}")
                self.analysis_results = {}
    
    def _save_analysis_data(self) -> None:
        """Save analysis results to JSON file."""
        try:
            with open(PORTFOLIO_DATA_FILE, 'w') as f:
                json.dump(self.analysis_results, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving analysis data: {e}")
    
    def _load_recommendations(self) -> None:
        """Load recommendations from JSON file."""
        if SENTIMENT_DATA_FILE.exists():
            try:
                with open(SENTIMENT_DATA_FILE, 'r') as f:
                    data = json.load(f)
                    # Note: In a full implementation, we'd deserialize Recommendation objects
                    self.recommendations = data
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error loading recommendations: {e}")
                self.recommendations = {}
    
    def _save_recommendations(self) -> None:
        """Save recommendations to JSON file."""
        try:
            with open(SENTIMENT_DATA_FILE, 'w') as f:
                json.dump(self.recommendations, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving recommendations: {e}")
    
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
        Create a new user profile through the UserAgent.
        
        Returns:
            UserProfile: Created user profile
        """
        profile = self.user_agent.create_user_profile(
            user_id=user_id,
            name=name,
            age=age,
            income=income,
            risk_level=risk_level,
            experience_level=experience_level,
            investment_goals=investment_goals,
            time_horizon_years=time_horizon_years,
            portfolio_value=portfolio_value,
            monthly_investment=monthly_investment,
            current_holdings=current_holdings,
            constraints=constraints
        )
        
        # Initialize analysis and recommendation storage for new user
        if user_id not in self.analysis_results:
            self.analysis_results[user_id] = []
        if user_id not in self.recommendations:
            self.recommendations[user_id] = []
        
        self._save_analysis_data()
        self._save_recommendations()
        
        return profile
    
    def get_user_profile(self, user_id: str) -> Optional[UserProfile]:
        """Get user profile by ID."""
        return self.user_agent.get_user_profile(user_id)
    
    def update_user_profile(self, user_id: str, **updates) -> Optional[UserProfile]:
        """Update user profile."""
        return self.user_agent.update_user_profile(user_id, **updates)
    
    def add_stock_holding(
        self, 
        user_id: str, 
        symbol: str, 
        shares: float, 
        purchase_price: float,
        current_price: Optional[float] = None,
        sector: Optional[str] = None
    ) -> bool:
        """Add stock holding to user's portfolio."""
        return self.user_agent.add_stock_holding(
            user_id, symbol, shares, purchase_price, current_price, sector
        )
    
    def remove_stock_holding(self, user_id: str, symbol: str) -> bool:
        """Remove stock holding from user's portfolio."""
        return self.user_agent.remove_stock_holding(user_id, symbol)
    
    def get_portfolio_summary(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive portfolio summary."""
        return self.user_agent.get_portfolio_summary(user_id)
    
    def store_analysis_result(self, user_id: str, analysis: Dict[str, Any]) -> None:
        """
        Store analysis result for a user.
        
        Args:
            user_id: User identifier
            analysis: Analysis result to store (dict)
        """
        if user_id not in self.analysis_results:
            self.analysis_results[user_id] = []
        
        self.analysis_results[user_id].append(analysis)
        self._save_analysis_data()
        
        # Store in memory bank for other agents
        self.memory_bank.store_memory(
            agent_id=self.agent_id,
            memory_type=MemoryType.ANALYSIS_RESULT,
            user_id=user_id,
            title=f"Analysis: {analysis.get('analysis_type', 'portfolio')}",
            content=analysis,
            tags=["analysis", analysis.get('analysis_type', 'portfolio')],
            priority=MemoryPriority.HIGH
        )
        
        # Share context with other agents
        self.coordinator.share_context(
            sharing_agent=self.agent_id,
            user_id=user_id,
            context_data={
                "analysis_completed": True,
                "analysis_type": analysis.get('analysis_type', 'portfolio'),
                "timestamp": analysis.get('timestamp'),
                "risk_assessment": analysis.get('risk_assessment', {}),
                "diversification_score": analysis.get('diversification_score', 0)
            },
            memory_type=MemoryType.CONTEXT,
            priority=MemoryPriority.HIGH
        )
        
        # Assess quality of analysis
        assessment = self.quality_controller.assess_output_quality(
            agent_id=self.agent_id,
            output_id=f"analysis_{user_id}_{datetime.now().isoformat()}",
            output_type="portfolio_analysis",
            output_content=analysis,
            user_id=user_id,
            context={"action": "portfolio_analysis"}
        )
        
        # Optimize output based on quality assessment
        optimized_analysis = self.quality_controller.optimize_agent_output(
            agent_id=self.agent_id,
            output_content=analysis,
            assessment=assessment
        )
        
        # Update stored analysis with optimized version
        if user_id in self.analysis_results:
            self.analysis_results[user_id][-1] = optimized_analysis
    
    def get_analysis_history(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get analysis history for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of analysis results
        """
        return self.analysis_results.get(user_id, [])
    
    def store_recommendation(self, user_id: str, recommendation: Recommendation) -> None:
        """
        Store recommendation for a user.
        
        Args:
            user_id: User identifier
            recommendation: Recommendation to store
        """
        if user_id not in self.recommendations:
            self.recommendations[user_id] = []
        
        # Convert to dict for JSON storage
        rec_dict = recommendation.dict()
        rec_dict['timestamp'] = recommendation.timestamp.isoformat()
        
        self.recommendations[user_id].append(rec_dict)
        self._save_recommendations()
    
    def get_recommendation_history(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get recommendation history for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of recommendations
        """
        return self.recommendations.get(user_id, [])
    
    def get_latest_recommendations(self, user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get latest recommendations for a user.
        
        Args:
            user_id: User identifier
            limit: Maximum number of recommendations to return
            
        Returns:
            List of latest recommendations
        """
        history = self.get_recommendation_history(user_id)
        return sorted(history, key=lambda x: x['timestamp'], reverse=True)[:limit]
    
    def generate_basic_portfolio_analysis(self, user_id: str) -> Dict[str, Any]:
        """
        Generate basic portfolio analysis for a user.
        This is a placeholder for future statistical analysis agents.
        
        Args:
            user_id: User identifier
            
        Returns:
            Basic analysis results
        """
        profile = self.get_user_profile(user_id)
        if not profile:
            return {"error": "User profile not found"}
        
        portfolio_metrics = profile.calculate_portfolio_metrics()
        
        # Basic analysis
        analysis = {
            "user_id": user_id,
            "analysis_type": "basic_portfolio",
            "timestamp": datetime.now().isoformat(),
            "portfolio_metrics": portfolio_metrics,
            "risk_assessment": self._assess_risk_level(profile, portfolio_metrics),
            "diversification_score": self._calculate_diversification_score(portfolio_metrics),
            "recommendations": self._generate_basic_recommendations(profile, portfolio_metrics)
        }
        
        # Store analysis result (convert to dict for storage)
        analysis_result = {
            "user_id": user_id,
            "analysis_type": "basic_portfolio",
            "timestamp": datetime.now().isoformat(),
            **analysis
        }
        self.store_analysis_result(user_id, analysis_result)
        
        return analysis
    
    def _assess_risk_level(self, profile: UserProfile, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Assess portfolio risk level based on profile and metrics."""
        risk_factors = []
        
        # Check diversification
        if metrics['num_holdings'] < profile.constraints.min_diversification_stocks:
            risk_factors.append("Low diversification - too few holdings")
        
        # Check single stock concentration
        if metrics['largest_holding_weight'] > profile.constraints.max_single_stock_weight:
            risk_factors.append(f"High concentration in single stock ({metrics['largest_holding_weight']:.1%})")
        
        # Check sector concentration
        for sector, weight in metrics['sector_diversification'].items():
            if weight > profile.constraints.max_sector_weight:
                risk_factors.append(f"High concentration in {sector} sector ({weight:.1%})")
        
        risk_level = "low"
        if len(risk_factors) > 2:
            risk_level = "high"
        elif len(risk_factors) > 0:
            risk_level = "medium"
        
        return {
            "level": risk_level,
            "factors": risk_factors,
            "user_risk_tolerance": profile.risk_level.value
        }
    
    def _calculate_diversification_score(self, metrics: Dict[str, Any]) -> float:
        """Calculate diversification score (0-1, higher is better)."""
        num_holdings = metrics['num_holdings']
        sector_count = len(metrics['sector_diversification'])
        
        # Simple scoring based on number of holdings and sectors
        holdings_score = min(num_holdings / 20, 1.0)  # Max score at 20+ holdings
        sector_score = min(sector_count / 10, 1.0)    # Max score at 10+ sectors
        
        return (holdings_score + sector_score) / 2
    
    def _generate_basic_recommendations(self, profile: UserProfile, metrics: Dict[str, Any]) -> List[str]:
        """Generate basic recommendations based on portfolio analysis."""
        recommendations = []
        
        # Diversification recommendations
        if metrics['num_holdings'] < profile.constraints.min_diversification_stocks:
            recommendations.append(f"Consider adding more stocks to reach minimum of {profile.constraints.min_diversification_stocks} holdings")
        
        # Sector diversification
        if len(metrics['sector_diversification']) < 3:
            recommendations.append("Consider diversifying across more sectors")
        
        # Risk tolerance alignment
        if profile.risk_level.value == "conservative" and metrics['largest_holding_weight'] > 0.15:
            recommendations.append("Consider reducing concentration in individual stocks for conservative approach")
        
        # Investment goals alignment
        if "retirement" in [goal.value for goal in profile.investment_goals] and profile.time_horizon_years < 10:
            recommendations.append("Consider longer-term investments for retirement goals")
        
        return recommendations
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status and statistics."""
        total_users = len(self.user_agent.list_all_users())
        total_analyses = sum(len(analyses) for analyses in self.analysis_results.values())
        total_recommendations = sum(len(recs) for recs in self.recommendations.values())
        
        return {
            "total_users": total_users,
            "total_analyses": total_analyses,
            "total_recommendations": total_recommendations,
            "data_files": {
                "user_profiles": USER_PROFILES_FILE.exists(),
                "portfolio_data": PORTFOLIO_DATA_FILE.exists(),
                "sentiment_data": SENTIMENT_DATA_FILE.exists()
            },
            "last_updated": datetime.now().isoformat()
        }
    
    def generate_comprehensive_report(
        self, 
        user_id: str, 
        include_sentiment: bool = True, 
        include_recommendations: bool = True
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive report combining profile, portfolio, and sentiment data.
        
        Args:
            user_id: User identifier
            include_sentiment: Whether to include sentiment analysis
            include_recommendations: Whether to include recommendations
            
        Returns:
            Comprehensive report dictionary
        """
        # Get profile
        profile = self.get_user_profile(user_id)
        if not profile:
            return {"error": f"User profile not found: {user_id}"}
        
        # Get portfolio summary
        portfolio_summary = self.get_portfolio_summary(user_id)
        
        # Get portfolio analysis
        analysis = self.generate_basic_portfolio_analysis(user_id)
        
        # Build comprehensive report
        report = {
            "user_profile": profile.dict(),
            "portfolio_summary": portfolio_summary,
            "portfolio_analysis": analysis,
            "report_timestamp": analysis.get("timestamp")
        }
        
        # Add sentiment data if requested
        if include_sentiment:
            try:
                from agents.user_sentiment_agent import UserSentimentAgent
                sentiment_agent = UserSentimentAgent()
                latest_sentiment = sentiment_agent.get_latest_sentiment(user_id)
                sentiment_insights = sentiment_agent.generate_sentiment_insights(user_id)
                
                report["sentiment_data"] = {
                    "latest_sentiment": latest_sentiment.dict() if latest_sentiment else None,
                    "insights": sentiment_insights
                }
            except Exception as e:
                report["sentiment_data"] = {"error": f"Failed to load sentiment data: {str(e)}"}
        
        # Add recommendations if requested
        if include_recommendations:
            recommendations = self.get_latest_recommendations(user_id, 10)
            report["recommendations"] = recommendations
        
        return report

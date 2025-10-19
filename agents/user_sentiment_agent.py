"""
UserSentimentAgent - Captures and analyzes user emotions and subjective goals.
Handles natural language input for sentiment analysis and goal prioritization.
Now includes memory bank integration for agent coordination.
"""
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

from models import UserSentiment, UserProfile
from config.config import SENTIMENT_DATA_FILE
from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator, CoordinationRequestType


class UserSentimentAgent:
    """
    Agent responsible for capturing and managing user sentiment data.
    Processes natural language input to understand user emotions, concerns, and goals.
    Now includes memory bank integration for agent coordination.
    """
    
    def __init__(self, data_file: Path = SENTIMENT_DATA_FILE, memory_bank: MemoryBank = None, coordinator: AgentCoordinator = None):
        self.data_file = data_file
        self.sentiment_history: Dict[str, List[UserSentiment]] = {}
        self.memory_bank = memory_bank or MemoryBank()
        self.coordinator = coordinator or AgentCoordinator(self.memory_bank)
        self.agent_id = "sentiment-agent"
        self._load_sentiment_data()
        self._register_with_coordinator()
    
    def _register_with_coordinator(self) -> None:
        """Register this agent with the coordinator."""
        capabilities = [
            "sentiment_analysis",
            "emotional_state_tracking",
            "market_sentiment",
            "user_concerns"
        ]
        self.coordinator.register_agent(self.agent_id, capabilities, self._handle_coordination_request)
    
    def _handle_coordination_request(self, request) -> None:
        """Handle coordination requests from other agents."""
        try:
            if request.request_type == CoordinationRequestType.SENTIMENT_REQUEST:
                if request.user_id:
                    # Get latest sentiment and insights
                    latest_sentiment = self.get_latest_sentiment(request.user_id)
                    insights = self.generate_sentiment_insights(request.user_id)
                    
                    response_data = {
                        "latest_sentiment": latest_sentiment.dict() if latest_sentiment else None,
                        "sentiment_insights": insights,
                        "sentiment_history_count": len(self.get_sentiment_history(request.user_id))
                    }
                    self.coordinator.respond_to_request(request.id, self.agent_id, response_data)
        except Exception as e:
            self.coordinator.respond_to_request(request.id, self.agent_id, None, str(e))
    
    def _load_sentiment_data(self) -> None:
        """Load sentiment data from JSON file."""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    for user_id, sentiment_list in data.items():
                        sentiments = []
                        for sentiment_data in sentiment_list:
                            # Convert timestamp string back to datetime
                            sentiment_data['timestamp'] = datetime.fromisoformat(sentiment_data['timestamp'])
                            sentiments.append(UserSentiment(**sentiment_data))
                        self.sentiment_history[user_id] = sentiments
            except (json.JSONDecodeError, KeyError, ValueError) as e:
                print(f"Error loading sentiment data: {e}")
                self.sentiment_history = {}
    
    def _save_sentiment_data(self) -> None:
        """Save sentiment data to JSON file."""
        try:
            data = {}
            for user_id, sentiments in self.sentiment_history.items():
                sentiment_list = []
                for sentiment in sentiments:
                    sentiment_dict = sentiment.dict()
                    sentiment_dict['timestamp'] = sentiment.timestamp.isoformat()
                    sentiment_list.append(sentiment_dict)
                data[user_id] = sentiment_list
            
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving sentiment data: {e}")
    
    def capture_sentiment(
        self,
        user_id: str,
        market_sentiment: str,
        confidence_level: float,
        concerns: Optional[List[str]] = None,
        goals_priority: Optional[Dict[str, float]] = None,
        risk_tolerance_change: Optional[float] = None,
        notes: Optional[str] = None
    ) -> UserSentiment:
        """
        Capture user sentiment data.
        
        Args:
            user_id: User identifier
            market_sentiment: Market sentiment (bullish/bearish/neutral)
            confidence_level: Confidence in market view (0-1)
            concerns: List of current concerns
            goals_priority: Dictionary of goal priorities
            risk_tolerance_change: Change in risk tolerance (-1 to 1)
            notes: Additional notes
            
        Returns:
            UserSentiment: Captured sentiment data
        """
        # Validate market sentiment
        valid_sentiments = ["bullish", "bearish", "neutral"]
        if market_sentiment.lower() not in valid_sentiments:
            raise ValueError(f"Invalid market sentiment: {market_sentiment}. Must be one of: {valid_sentiments}")
        
        # Validate confidence level
        if not 0 <= confidence_level <= 1:
            raise ValueError("Confidence level must be between 0 and 1")
        
        # Validate risk tolerance change
        if risk_tolerance_change is not None and not -1 <= risk_tolerance_change <= 1:
            raise ValueError("Risk tolerance change must be between -1 and 1")
        
        sentiment = UserSentiment(
            user_id=user_id,
            market_sentiment=market_sentiment.lower(),
            confidence_level=confidence_level,
            concerns=concerns or [],
            goals_priority=goals_priority or {},
            risk_tolerance_change=risk_tolerance_change,
            notes=notes
        )
        
        # Store sentiment
        if user_id not in self.sentiment_history:
            self.sentiment_history[user_id] = []
        
        self.sentiment_history[user_id].append(sentiment)
        self._save_sentiment_data()
        
        # Store in memory bank for other agents
        self.memory_bank.store_memory(
            agent_id=self.agent_id,
            memory_type=MemoryType.SENTIMENT_DATA,
            user_id=user_id,
            title=f"Sentiment: {sentiment.market_sentiment}",
            content=sentiment.dict(),
            tags=["sentiment", sentiment.market_sentiment, f"confidence_{int(sentiment.confidence_level*100)}"],
            priority=MemoryPriority.MEDIUM
        )
        
        # Share context with other agents
        self.coordinator.share_context(
            sharing_agent=self.agent_id,
            user_id=user_id,
            context_data={
                "sentiment_updated": True,
                "market_sentiment": sentiment.market_sentiment,
                "confidence_level": sentiment.confidence_level,
                "concerns": sentiment.concerns,
                "risk_tolerance_change": sentiment.risk_tolerance_change
            },
            memory_type=MemoryType.CONTEXT,
            priority=MemoryPriority.MEDIUM
        )
        
        return sentiment
    
    def capture_sentiment_from_text(
        self,
        user_id: str,
        text_input: str,
        confidence_level: Optional[float] = None
    ) -> UserSentiment:
        """
        Capture sentiment from natural language text input.
        This is a simplified version - in a full implementation, this would use NLP/LLM.
        
        Args:
            user_id: User identifier
            text_input: Natural language text describing user's feelings/concerns
            confidence_level: Optional confidence level (if not provided, will be estimated)
            
        Returns:
            UserSentiment: Parsed sentiment data
        """
        # Simple keyword-based sentiment analysis
        text_lower = text_input.lower()
        
        # Determine market sentiment
        bullish_keywords = ["bullish", "optimistic", "positive", "growth", "up", "rising", "gains"]
        bearish_keywords = ["bearish", "pessimistic", "negative", "decline", "down", "falling", "losses"]
        
        bullish_score = sum(1 for keyword in bullish_keywords if keyword in text_lower)
        bearish_score = sum(1 for keyword in bearish_keywords if keyword in text_lower)
        
        if bullish_score > bearish_score:
            market_sentiment = "bullish"
        elif bearish_score > bullish_score:
            market_sentiment = "bearish"
        else:
            market_sentiment = "neutral"
        
        # Estimate confidence level if not provided
        if confidence_level is None:
            # Simple heuristic based on text length and certainty words
            certainty_words = ["definitely", "certainly", "sure", "confident", "absolutely"]
            uncertainty_words = ["maybe", "perhaps", "might", "could", "possibly", "uncertain"]
            
            certainty_score = sum(1 for word in certainty_words if word in text_lower)
            uncertainty_score = sum(1 for word in uncertainty_words if word in text_lower)
            
            base_confidence = 0.5
            confidence_adjustment = (certainty_score - uncertainty_score) * 0.1
            confidence_level = max(0.1, min(0.9, base_confidence + confidence_adjustment))
        
        # Extract concerns (simple keyword matching)
        concern_keywords = {
            "inflation": ["inflation", "prices", "cost of living"],
            "recession": ["recession", "economic downturn", "market crash"],
            "volatility": ["volatility", "unstable", "uncertainty"],
            "interest rates": ["interest rates", "fed", "monetary policy"],
            "geopolitical": ["war", "conflict", "geopolitical", "tensions"],
            "technology": ["tech", "technology", "innovation", "disruption"]
        }
        
        concerns = []
        for concern, keywords in concern_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                concerns.append(concern)
        
        # Extract goal priorities (simple pattern matching)
        goal_keywords = {
            "retirement": ["retirement", "retire", "pension"],
            "wealth_building": ["wealth", "rich", "millionaire", "financial freedom"],
            "income_generation": ["income", "dividend", "cash flow"],
            "capital_preservation": ["preserve", "protect", "safe", "conservative"],
            "speculation": ["speculate", "gamble", "risk", "aggressive"]
        }
        
        goals_priority = {}
        for goal, keywords in goal_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                goals_priority[goal] = 0.8  # Default high priority if mentioned
        
        return self.capture_sentiment(
            user_id=user_id,
            market_sentiment=market_sentiment,
            confidence_level=confidence_level,
            concerns=concerns,
            goals_priority=goals_priority,
            notes=text_input
        )
    
    def get_sentiment_history(self, user_id: str) -> List[UserSentiment]:
        """Get sentiment history for a user."""
        return self.sentiment_history.get(user_id, [])
    
    def get_latest_sentiment(self, user_id: str) -> Optional[UserSentiment]:
        """Get the most recent sentiment for a user."""
        history = self.get_sentiment_history(user_id)
        return history[-1] if history else None
    
    def get_sentiment_trend(self, user_id: str, days: int = 30) -> Dict[str, Any]:
        """
        Analyze sentiment trend over time.
        
        Args:
            user_id: User identifier
            days: Number of days to analyze
            
        Returns:
            Sentiment trend analysis
        """
        history = self.get_sentiment_history(user_id)
        if not history:
            return {"error": "No sentiment data available"}
        
        # Filter by date range
        cutoff_date = datetime.now().timestamp() - (days * 24 * 60 * 60)
        recent_sentiments = [
            s for s in history 
            if s.timestamp.timestamp() > cutoff_date
        ]
        
        if not recent_sentiments:
            return {"error": f"No sentiment data in the last {days} days"}
        
        # Analyze trends
        sentiment_counts = {"bullish": 0, "bearish": 0, "neutral": 0}
        confidence_scores = []
        concern_frequency = {}
        risk_changes = []
        
        for sentiment in recent_sentiments:
            sentiment_counts[sentiment.market_sentiment] += 1
            confidence_scores.append(sentiment.confidence_level)
            
            for concern in sentiment.concerns:
                concern_frequency[concern] = concern_frequency.get(concern, 0) + 1
            
            if sentiment.risk_tolerance_change is not None:
                risk_changes.append(sentiment.risk_tolerance_change)
        
        # Calculate averages
        avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
        avg_risk_change = sum(risk_changes) / len(risk_changes) if risk_changes else 0
        
        # Determine dominant sentiment
        dominant_sentiment = max(sentiment_counts, key=sentiment_counts.get)
        
        # Top concerns
        top_concerns = sorted(concern_frequency.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return {
            "period_days": days,
            "total_entries": len(recent_sentiments),
            "sentiment_distribution": sentiment_counts,
            "dominant_sentiment": dominant_sentiment,
            "average_confidence": avg_confidence,
            "average_risk_change": avg_risk_change,
            "top_concerns": [concern for concern, _ in top_concerns],
            "trend_analysis": self._analyze_sentiment_trend(recent_sentiments)
        }
    
    def _analyze_sentiment_trend(self, sentiments: List[UserSentiment]) -> Dict[str, Any]:
        """Analyze the trend in sentiment over time."""
        if len(sentiments) < 2:
            return {"trend": "insufficient_data"}
        
        # Sort by timestamp
        sorted_sentiments = sorted(sentiments, key=lambda x: x.timestamp)
        
        # Calculate trend
        first_half = sorted_sentiments[:len(sorted_sentiments)//2]
        second_half = sorted_sentiments[len(sorted_sentiments)//2:]
        
        first_avg_confidence = sum(s.confidence_level for s in first_half) / len(first_half)
        second_avg_confidence = sum(s.confidence_level for s in second_half) / len(second_half)
        
        confidence_trend = "improving" if second_avg_confidence > first_avg_confidence else "declining"
        
        # Sentiment shift analysis
        first_sentiments = [s.market_sentiment for s in first_half]
        second_sentiments = [s.market_sentiment for s in second_half]
        
        first_dominant = max(set(first_sentiments), key=first_sentiments.count)
        second_dominant = max(set(second_sentiments), key=second_sentiments.count)
        
        sentiment_shift = "stable" if first_dominant == second_dominant else f"{first_dominant}_to_{second_dominant}"
        
        return {
            "confidence_trend": confidence_trend,
            "sentiment_shift": sentiment_shift,
            "trend_strength": abs(second_avg_confidence - first_avg_confidence)
        }
    
    def generate_sentiment_insights(self, user_id: str) -> Dict[str, Any]:
        """
        Generate insights based on user's sentiment history.
        
        Args:
            user_id: User identifier
            
        Returns:
            Sentiment insights and recommendations
        """
        history = self.get_sentiment_history(user_id)
        if not history:
            return {"error": "No sentiment data available"}
        
        latest = self.get_latest_sentiment(user_id)
        trend = self.get_sentiment_trend(user_id)
        
        insights = {
            "current_sentiment": {
                "market_outlook": latest.market_sentiment,
                "confidence": latest.confidence_level,
                "main_concerns": latest.concerns,
                "risk_tolerance_change": latest.risk_tolerance_change
            },
            "trend_analysis": trend,
            "recommendations": self._generate_sentiment_recommendations(latest, trend)
        }
        
        return insights
    
    def _generate_sentiment_recommendations(
        self, 
        latest_sentiment: UserSentiment, 
        trend: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations based on sentiment analysis."""
        recommendations = []
        
        # Confidence-based recommendations
        if latest_sentiment.confidence_level < 0.3:
            recommendations.append("Consider consulting with a financial advisor due to low confidence in market outlook")
        elif latest_sentiment.confidence_level > 0.8:
            recommendations.append("High confidence detected - ensure decisions are based on data, not emotions")
        
        # Sentiment-based recommendations
        if latest_sentiment.market_sentiment == "bearish" and latest_sentiment.confidence_level > 0.6:
            recommendations.append("Bearish sentiment with high confidence - consider defensive positioning")
        elif latest_sentiment.market_sentiment == "bullish" and latest_sentiment.confidence_level > 0.6:
            recommendations.append("Bullish sentiment with high confidence - ensure portfolio is not over-leveraged")
        
        # Risk tolerance change recommendations
        if latest_sentiment.risk_tolerance_change and abs(latest_sentiment.risk_tolerance_change) > 0.3:
            if latest_sentiment.risk_tolerance_change > 0:
                recommendations.append("Significant increase in risk tolerance - review portfolio allocation")
            else:
                recommendations.append("Significant decrease in risk tolerance - consider more conservative investments")
        
        # Concern-based recommendations
        if "recession" in latest_sentiment.concerns:
            recommendations.append("Recession concerns detected - consider building emergency fund and reducing debt")
        if "inflation" in latest_sentiment.concerns:
            recommendations.append("Inflation concerns - consider inflation-protected investments")
        
        return recommendations

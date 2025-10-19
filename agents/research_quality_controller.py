"""
Research Quality Controller Agent - Ensures high-quality research and analysis outputs.
Based on the mcp-agent framework's Evaluator-Optimizer pattern.
"""
import json
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from dataclasses import dataclass
from enum import Enum

from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator, CoordinationRequestType


class QualityLevel(str, Enum):
    """Quality assessment levels."""
    EXCELLENT = "excellent"
    GOOD = "good"
    ACCEPTABLE = "acceptable"
    POOR = "poor"
    CRITICAL = "critical"


class QualityMetric(str, Enum):
    """Quality metrics to evaluate."""
    ACCURACY = "accuracy"
    COMPLETENESS = "completeness"
    RELEVANCE = "relevance"
    CONSISTENCY = "consistency"
    TIMELINESS = "timeliness"
    CLARITY = "clarity"
    SOURCE_CREDIBILITY = "source_credibility"


@dataclass
class QualityAssessment:
    """Quality assessment result."""
    agent_id: str
    output_id: str
    output_type: str
    user_id: Optional[str]
    overall_quality: QualityLevel
    metrics: Dict[QualityMetric, float]  # 0.0 to 1.0 scores
    issues: List[str]
    recommendations: List[str]
    assessed_at: datetime
    assessor_id: str = "research-quality-controller"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            'agent_id': self.agent_id,
            'output_id': self.output_id,
            'output_type': self.output_type,
            'user_id': self.user_id,
            'overall_quality': self.overall_quality.value,
            'metrics': {k.value: v for k, v in self.metrics.items()},
            'issues': self.issues,
            'recommendations': self.recommendations,
            'assessed_at': self.assessed_at.isoformat(),
            'assessor_id': self.assessor_id
        }


class ResearchQualityController:
    """
    Research Quality Controller Agent.
    
    Evaluates and optimizes the quality of outputs from other agents using
    the Evaluator-Optimizer pattern from mcp-agent framework.
    """
    
    def __init__(self, memory_bank: MemoryBank = None, coordinator: AgentCoordinator = None):
        self.memory_bank = memory_bank or MemoryBank()
        self.coordinator = coordinator or AgentCoordinator(self.memory_bank)
        self.agent_id = "research-quality-controller"
        self.quality_thresholds = self._initialize_quality_thresholds()
        self.assessment_history: Dict[str, List[QualityAssessment]] = {}
        self._register_with_coordinator()
    
    def _initialize_quality_thresholds(self) -> Dict[QualityMetric, float]:
        """Initialize quality thresholds for different metrics."""
        return {
            QualityMetric.ACCURACY: 0.8,
            QualityMetric.COMPLETENESS: 0.7,
            QualityMetric.RELEVANCE: 0.8,
            QualityMetric.CONSISTENCY: 0.7,
            QualityMetric.TIMELINESS: 0.6,
            QualityMetric.CLARITY: 0.7,
            QualityMetric.SOURCE_CREDIBILITY: 0.8
        }
    
    def _register_with_coordinator(self) -> None:
        """Register this agent with the coordinator."""
        capabilities = [
            "quality_assessment",
            "output_validation",
            "research_quality_control",
            "performance_monitoring"
        ]
        self.coordinator.register_agent(self.agent_id, capabilities, self._handle_coordination_request)
    
    def _handle_coordination_request(self, request) -> None:
        """Handle coordination requests from other agents."""
        try:
            if request.request_type == CoordinationRequestType.DATA_REQUEST:
                if "quality_assessment" in request.required_data:
                    # Provide quality assessment data
                    if request.user_id:
                        assessments = self.get_quality_history(request.user_id)
                        response_data = {
                            "quality_assessments": [a.to_dict() for a in assessments],
                            "quality_summary": self._generate_quality_summary(assessments)
                        }
                        self.coordinator.respond_to_request(request.id, self.agent_id, response_data)
        except Exception as e:
            self.coordinator.respond_to_request(request.id, self.agent_id, None, str(e))
    
    def assess_output_quality(
        self,
        agent_id: str,
        output_id: str,
        output_type: str,
        output_content: Dict[str, Any],
        user_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> QualityAssessment:
        """
        Assess the quality of an agent's output.
        
        Args:
            agent_id: ID of the agent that produced the output
            output_id: Unique identifier for the output
            output_type: Type of output (analysis, recommendation, etc.)
            output_content: The actual output content to assess
            user_id: Associated user ID
            context: Additional context for assessment
            
        Returns:
            QualityAssessment object with detailed evaluation
        """
        # Evaluate each quality metric
        metrics = {}
        issues = []
        recommendations = []
        
        # Accuracy assessment
        metrics[QualityMetric.ACCURACY] = self._assess_accuracy(output_content, context)
        if metrics[QualityMetric.ACCURACY] < self.quality_thresholds[QualityMetric.ACCURACY]:
            issues.append("Accuracy below threshold - data may be unreliable")
            recommendations.append("Verify data sources and calculations")
        
        # Completeness assessment
        metrics[QualityMetric.COMPLETENESS] = self._assess_completeness(output_content, output_type)
        if metrics[QualityMetric.COMPLETENESS] < self.quality_thresholds[QualityMetric.COMPLETENESS]:
            issues.append("Output incomplete - missing key information")
            recommendations.append("Include all required sections and data points")
        
        # Relevance assessment
        metrics[QualityMetric.RELEVANCE] = self._assess_relevance(output_content, user_id, context)
        if metrics[QualityMetric.RELEVANCE] < self.quality_thresholds[QualityMetric.RELEVANCE]:
            issues.append("Output not relevant to user context")
            recommendations.append("Tailor content to user's specific needs and goals")
        
        # Consistency assessment
        metrics[QualityMetric.CONSISTENCY] = self._assess_consistency(output_content, agent_id, user_id)
        if metrics[QualityMetric.CONSISTENCY] < self.quality_thresholds[QualityMetric.CONSISTENCY]:
            issues.append("Output inconsistent with previous analyses")
            recommendations.append("Ensure consistency with user profile and previous recommendations")
        
        # Timeliness assessment
        metrics[QualityMetric.TIMELINESS] = self._assess_timeliness(output_content, context)
        if metrics[QualityMetric.TIMELINESS] < self.quality_thresholds[QualityMetric.TIMELINESS]:
            issues.append("Output may be outdated")
            recommendations.append("Use most recent data and market information")
        
        # Clarity assessment
        metrics[QualityMetric.CLARITY] = self._assess_clarity(output_content)
        if metrics[QualityMetric.CLARITY] < self.quality_thresholds[QualityMetric.CLARITY]:
            issues.append("Output unclear or difficult to understand")
            recommendations.append("Improve explanation clarity and structure")
        
        # Source credibility assessment
        metrics[QualityMetric.SOURCE_CREDIBILITY] = self._assess_source_credibility(output_content)
        if metrics[QualityMetric.SOURCE_CREDIBILITY] < self.quality_thresholds[QualityMetric.SOURCE_CREDIBILITY]:
            issues.append("Sources may not be credible")
            recommendations.append("Use verified and authoritative data sources")
        
        # Calculate overall quality
        overall_quality = self._calculate_overall_quality(metrics, issues)
        
        # Create assessment
        assessment = QualityAssessment(
            agent_id=agent_id,
            output_id=output_id,
            output_type=output_type,
            user_id=user_id,
            overall_quality=overall_quality,
            metrics=metrics,
            issues=issues,
            recommendations=recommendations,
            assessed_at=datetime.now()
        )
        
        # Store assessment
        self._store_assessment(assessment)
        
        # Store in memory bank
        self.memory_bank.store_memory(
            agent_id=self.agent_id,
            memory_type=MemoryType.SHARED_KNOWLEDGE,
            user_id=user_id,
            title=f"Quality Assessment: {output_type}",
            content=assessment.to_dict(),
            tags=["quality_assessment", overall_quality.value, output_type],
            priority=MemoryPriority.HIGH if overall_quality in [QualityLevel.POOR, QualityLevel.CRITICAL] else MemoryPriority.MEDIUM
        )
        
        # Share quality insights with other agents
        self.coordinator.share_context(
            sharing_agent=self.agent_id,
            user_id=user_id,
            context_data={
                "quality_assessment_completed": True,
                "overall_quality": overall_quality.value,
                "critical_issues": len([i for i in issues if "critical" in i.lower()]),
                "recommendations_count": len(recommendations),
                "output_type": output_type,
                "agent_id": agent_id
            },
            memory_type=MemoryType.CONTEXT,
            priority=MemoryPriority.HIGH if overall_quality in [QualityLevel.POOR, QualityLevel.CRITICAL] else MemoryPriority.MEDIUM
        )
        
        return assessment
    
    def _assess_accuracy(self, output_content: Dict[str, Any], context: Optional[Dict[str, Any]]) -> float:
        """Assess accuracy of the output."""
        score = 0.8  # Base score
        
        # Check for data validation
        if "data_sources" in output_content:
            score += 0.1
        
        # Check for calculations
        if "calculations" in output_content or "metrics" in output_content:
            score += 0.1
        
        # Check for error handling
        if "error_margin" in output_content or "confidence_interval" in output_content:
            score += 0.1
        
        return min(1.0, score)
    
    def _assess_completeness(self, output_content: Dict[str, Any], output_type: str) -> float:
        """Assess completeness of the output."""
        required_fields = {
            "portfolio_analysis": ["risk_assessment", "diversification_score", "recommendations"],
            "sentiment_analysis": ["market_sentiment", "confidence_level", "concerns"],
            "user_profile": ["name", "risk_level", "investment_goals"],
            "recommendation": ["action", "rationale", "risk_level"]
        }
        
        required = required_fields.get(output_type, [])
        if not required:
            return 0.8  # Default score for unknown types
        
        present_fields = sum(1 for field in required if field in output_content)
        return present_fields / len(required)
    
    def _assess_relevance(self, output_content: Dict[str, Any], user_id: Optional[str], context: Optional[Dict[str, Any]]) -> float:
        """Assess relevance to user context."""
        score = 0.7  # Base score
        
        # Check if output is personalized
        if user_id and "user_id" in output_content:
            score += 0.1
        
        # Check for user-specific recommendations
        if "personalized" in str(output_content).lower():
            score += 0.1
        
        # Check for context awareness
        if context and any(key in output_content for key in context.keys()):
            score += 0.1
        
        return min(1.0, score)
    
    def _assess_consistency(self, output_content: Dict[str, Any], agent_id: str, user_id: Optional[str]) -> float:
        """Assess consistency with previous outputs."""
        if not user_id:
            return 0.8  # Default score if no user context
        
        # Get previous assessments for this user and agent
        previous_assessments = self.get_quality_history(user_id, agent_id)
        if not previous_assessments:
            return 0.8  # No previous data to compare
        
        # Simple consistency check - could be enhanced with more sophisticated logic
        recent_assessment = previous_assessments[-1]
        if recent_assessment.overall_quality == QualityLevel.EXCELLENT:
            return 0.9
        elif recent_assessment.overall_quality == QualityLevel.GOOD:
            return 0.8
        else:
            return 0.7
    
    def _assess_timeliness(self, output_content: Dict[str, Any], context: Optional[Dict[str, Any]]) -> float:
        """Assess timeliness of the output."""
        score = 0.8  # Base score
        
        # Check for timestamp
        if "timestamp" in output_content or "created_at" in output_content:
            score += 0.1
        
        # Check for recent data indicators
        if "latest" in str(output_content).lower() or "current" in str(output_content).lower():
            score += 0.1
        
        return min(1.0, score)
    
    def _assess_clarity(self, output_content: Dict[str, Any]) -> float:
        """Assess clarity of the output."""
        score = 0.7  # Base score
        
        # Check for structured output
        if isinstance(output_content, dict) and len(output_content) > 0:
            score += 0.1
        
        # Check for explanations
        if "explanation" in output_content or "rationale" in output_content:
            score += 0.1
        
        # Check for summary
        if "summary" in output_content or "conclusion" in output_content:
            score += 0.1
        
        return min(1.0, score)
    
    def _assess_source_credibility(self, output_content: Dict[str, Any]) -> float:
        """Assess credibility of sources."""
        score = 0.7  # Base score
        
        # Check for source attribution
        if "sources" in output_content or "references" in output_content:
            score += 0.2
        
        # Check for data validation
        if "verified" in str(output_content).lower():
            score += 0.1
        
        return min(1.0, score)
    
    def _calculate_overall_quality(self, metrics: Dict[QualityMetric, float], issues: List[str]) -> QualityLevel:
        """Calculate overall quality level based on metrics and issues."""
        # Calculate weighted average
        weights = {
            QualityMetric.ACCURACY: 0.25,
            QualityMetric.COMPLETENESS: 0.20,
            QualityMetric.RELEVANCE: 0.20,
            QualityMetric.CONSISTENCY: 0.15,
            QualityMetric.TIMELINESS: 0.10,
            QualityMetric.CLARITY: 0.05,
            QualityMetric.SOURCE_CREDIBILITY: 0.05
        }
        
        weighted_score = sum(metrics[metric] * weights[metric] for metric in metrics)
        
        # Adjust for critical issues
        critical_issues = len([issue for issue in issues if "critical" in issue.lower()])
        weighted_score -= critical_issues * 0.2
        
        # Determine quality level
        if weighted_score >= 0.9:
            return QualityLevel.EXCELLENT
        elif weighted_score >= 0.8:
            return QualityLevel.GOOD
        elif weighted_score >= 0.7:
            return QualityLevel.ACCEPTABLE
        elif weighted_score >= 0.5:
            return QualityLevel.POOR
        else:
            return QualityLevel.CRITICAL
    
    def _store_assessment(self, assessment: QualityAssessment) -> None:
        """Store quality assessment in history."""
        key = f"{assessment.agent_id}_{assessment.user_id or 'global'}"
        if key not in self.assessment_history:
            self.assessment_history[key] = []
        
        self.assessment_history[key].append(assessment)
        
        # Keep only last 100 assessments per key
        if len(self.assessment_history[key]) > 100:
            self.assessment_history[key] = self.assessment_history[key][-100:]
    
    def get_quality_history(self, user_id: Optional[str] = None, agent_id: Optional[str] = None) -> List[QualityAssessment]:
        """Get quality assessment history."""
        if user_id and agent_id:
            key = f"{agent_id}_{user_id}"
            return self.assessment_history.get(key, [])
        elif user_id:
            # Get all assessments for user
            user_assessments = []
            for key, assessments in self.assessment_history.items():
                if key.endswith(f"_{user_id}"):
                    user_assessments.extend(assessments)
            return sorted(user_assessments, key=lambda x: x.assessed_at)
        else:
            # Get all assessments
            all_assessments = []
            for assessments in self.assessment_history.values():
                all_assessments.extend(assessments)
            return sorted(all_assessments, key=lambda x: x.assessed_at)
    
    def _generate_quality_summary(self, assessments: List[QualityAssessment]) -> Dict[str, Any]:
        """Generate quality summary from assessments."""
        if not assessments:
            return {"message": "No quality assessments available"}
        
        quality_counts = {}
        for assessment in assessments:
            quality = assessment.overall_quality.value
            quality_counts[quality] = quality_counts.get(quality, 0) + 1
        
        avg_metrics = {}
        for metric in QualityMetric:
            scores = [a.metrics.get(metric, 0) for a in assessments if metric in a.metrics]
            if scores:
                avg_metrics[metric.value] = sum(scores) / len(scores)
        
        return {
            "total_assessments": len(assessments),
            "quality_distribution": quality_counts,
            "average_metrics": avg_metrics,
            "latest_assessment": assessments[-1].to_dict() if assessments else None
        }
    
    def get_agent_performance_report(self, agent_id: str) -> Dict[str, Any]:
        """Get performance report for a specific agent."""
        agent_assessments = []
        for key, assessments in self.assessment_history.items():
            if key.startswith(f"{agent_id}_"):
                agent_assessments.extend(assessments)
        
        if not agent_assessments:
            return {"message": f"No assessments found for agent {agent_id}"}
        
        # Calculate performance metrics
        quality_distribution = {}
        for assessment in agent_assessments:
            quality = assessment.overall_quality.value
            quality_distribution[quality] = quality_distribution.get(quality, 0) + 1
        
        # Calculate average metrics
        avg_metrics = {}
        for metric in QualityMetric:
            scores = [a.metrics.get(metric, 0) for a in agent_assessments if metric in a.metrics]
            if scores:
                avg_metrics[metric.value] = sum(scores) / len(scores)
        
        # Identify common issues
        all_issues = []
        for assessment in agent_assessments:
            all_issues.extend(assessment.issues)
        
        issue_counts = {}
        for issue in all_issues:
            issue_counts[issue] = issue_counts.get(issue, 0) + 1
        
        return {
            "agent_id": agent_id,
            "total_assessments": len(agent_assessments),
            "quality_distribution": quality_distribution,
            "average_metrics": avg_metrics,
            "common_issues": sorted(issue_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            "performance_trend": "improving" if len(agent_assessments) > 1 and 
                               agent_assessments[-1].overall_quality.value > agent_assessments[0].overall_quality.value 
                               else "stable"
        }
    
    def optimize_agent_output(
        self,
        agent_id: str,
        output_content: Dict[str, Any],
        assessment: QualityAssessment
    ) -> Dict[str, Any]:
        """
        Optimize agent output based on quality assessment.
        Implements the Optimizer part of the Evaluator-Optimizer pattern.
        
        Args:
            agent_id: ID of the agent
            output_content: Original output content
            assessment: Quality assessment result
            
        Returns:
            Optimized output content
        """
        optimized_output = output_content.copy()
        
        # Apply optimizations based on assessment
        if assessment.overall_quality in [QualityLevel.POOR, QualityLevel.CRITICAL]:
            # Add quality improvements
            optimized_output["quality_improvements"] = assessment.recommendations
            optimized_output["quality_issues"] = assessment.issues
            optimized_output["quality_score"] = assessment.overall_quality.value
        
        # Add quality metadata
        optimized_output["quality_metadata"] = {
            "assessed_at": assessment.assessed_at.isoformat(),
            "assessor": assessment.assessor_id,
            "overall_quality": assessment.overall_quality.value,
            "metrics": {k.value: v for k, v in assessment.metrics.items()}
        }
        
        return optimized_output
    
    def set_quality_thresholds(self, thresholds: Dict[QualityMetric, float]) -> None:
        """Update quality thresholds."""
        self.quality_thresholds.update(thresholds)
    
    def get_quality_thresholds(self) -> Dict[QualityMetric, float]:
        """Get current quality thresholds."""
        return self.quality_thresholds.copy()

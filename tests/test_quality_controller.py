"""
Test script for the Research Quality Controller system.
"""
import json
from datetime import datetime
from pathlib import Path

from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator
from agents.research_quality_controller import ResearchQualityController, QualityLevel, QualityMetric
from agents.user_agent import UserAgent
from master_agent import MasterAgent


def test_quality_controller_basic_operations():
    """Test basic quality controller operations."""
    print("=== Testing Quality Controller Basic Operations ===")
    
    # Create quality controller
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    quality_controller = ResearchQualityController(memory_bank, coordinator)
    
    # Test output assessment
    test_output = {
        "user_id": "test_user",
        "analysis_type": "portfolio_analysis",
        "risk_assessment": {"level": "moderate", "factors": ["diversification"]},
        "diversification_score": 0.8,
        "recommendations": ["Rebalance portfolio", "Add international exposure"],
        "timestamp": datetime.now().isoformat(),
        "data_sources": ["market_data", "user_profile"],
        "calculations": {"portfolio_value": 50000, "risk_score": 0.6}
    }
    
    assessment = quality_controller.assess_output_quality(
        agent_id="test-agent",
        output_id="test_output_001",
        output_type="portfolio_analysis",
        output_content=test_output,
        user_id="test_user",
        context={"action": "test_assessment"}
    )
    
    print(f"Quality assessment completed:")
    print(f"  Overall quality: {assessment.overall_quality.value}")
    print(f"  Metrics: {json.dumps({k.value: v for k, v in assessment.metrics.items()}, indent=2)}")
    print(f"  Issues: {assessment.issues}")
    print(f"  Recommendations: {assessment.recommendations}")
    
    # Test quality history
    history = quality_controller.get_quality_history("test_user")
    print(f"Quality history entries: {len(history)}")
    
    # Test performance report
    report = quality_controller.get_agent_performance_report("test-agent")
    print(f"Agent performance report: {json.dumps(report, indent=2)}")
    
    print("Quality controller basic operations test completed!\n")


def test_quality_controller_integration():
    """Test quality controller integration with other agents."""
    print("=== Testing Quality Controller Integration ===")
    
    # Create integrated system
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    quality_controller = ResearchQualityController(memory_bank, coordinator)
    user_agent = UserAgent(memory_bank=memory_bank, coordinator=coordinator, quality_controller=quality_controller)
    master_agent = MasterAgent(memory_bank=memory_bank, coordinator=coordinator)
    
    # Create a test user (this will trigger quality assessment)
    user_id = "quality_test_user"
    profile = user_agent.create_user_profile(
        user_id=user_id,
        name="Quality Test User",
        age=35,
        income=80000.0,
        risk_level="moderate",
        experience_level="intermediate",
        investment_goals=["retirement", "wealth_building"],
        time_horizon_years=25,
        portfolio_value=60000.0,
        monthly_investment=1200,
        current_holdings=[
            {"symbol": "AAPL", "shares": 20, "purchase_price": 150.0},
            {"symbol": "MSFT", "shares": 15, "purchase_price": 300.0}
        ]
    )
    print(f"Created user profile: {profile.name}")
    
    # Generate portfolio analysis (this will trigger quality assessment)
    analysis = master_agent.generate_basic_portfolio_analysis(user_id)
    print(f"Generated portfolio analysis: {analysis.get('analysis_type', 'unknown')}")
    
    # Check quality assessments
    user_assessments = quality_controller.get_quality_history(user_id)
    print(f"Quality assessments for user: {len(user_assessments)}")
    
    for assessment in user_assessments:
        print(f"  Assessment: {assessment.output_type} - {assessment.overall_quality.value}")
        print(f"    Issues: {len(assessment.issues)}")
        print(f"    Recommendations: {len(assessment.recommendations)}")
    
    # Test quality summary
    summary = quality_controller._generate_quality_summary(user_assessments)
    print(f"Quality summary: {json.dumps(summary, indent=2)}")
    
    print("Quality controller integration test completed!\n")


def test_quality_optimization():
    """Test quality optimization functionality."""
    print("=== Testing Quality Optimization ===")
    
    # Create quality controller
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    quality_controller = ResearchQualityController(memory_bank, coordinator)
    
    # Create a poor quality output
    poor_output = {
        "user_id": "test_user",
        "analysis_type": "portfolio_analysis",
        "risk_assessment": {},  # Missing data
        "recommendations": [],  # Empty recommendations
        "timestamp": "2023-01-01"  # Old timestamp
    }
    
    # Assess the poor output
    assessment = quality_controller.assess_output_quality(
        agent_id="test-agent",
        output_id="poor_output_001",
        output_type="portfolio_analysis",
        output_content=poor_output,
        user_id="test_user"
    )
    
    print(f"Poor output assessment: {assessment.overall_quality.value}")
    print(f"Issues found: {assessment.issues}")
    
    # Optimize the output
    optimized_output = quality_controller.optimize_agent_output(
        agent_id="test-agent",
        output_content=poor_output,
        assessment=assessment
    )
    
    print(f"Optimized output includes quality metadata: {'quality_metadata' in optimized_output}")
    print(f"Quality improvements: {optimized_output.get('quality_improvements', [])}")
    
    print("Quality optimization test completed!\n")


def test_quality_thresholds():
    """Test quality threshold management."""
    print("=== Testing Quality Thresholds ===")
    
    # Create quality controller
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    quality_controller = ResearchQualityController(memory_bank, coordinator)
    
    # Get current thresholds
    current_thresholds = quality_controller.get_quality_thresholds()
    print(f"Current thresholds: {json.dumps({k.value: v for k, v in current_thresholds.items()}, indent=2)}")
    
    # Update thresholds
    new_thresholds = {
        QualityMetric.ACCURACY: 0.9,
        QualityMetric.COMPLETENESS: 0.8,
        QualityMetric.RELEVANCE: 0.9
    }
    quality_controller.set_quality_thresholds(new_thresholds)
    
    # Verify thresholds were updated
    updated_thresholds = quality_controller.get_quality_thresholds()
    print(f"Updated thresholds: {json.dumps({k.value: v for k, v in updated_thresholds.items()}, indent=2)}")
    
    print("Quality thresholds test completed!\n")


def test_quality_metrics():
    """Test individual quality metrics assessment."""
    print("=== Testing Quality Metrics ===")
    
    # Create quality controller
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    quality_controller = ResearchQualityController(memory_bank, coordinator)
    
    # Test different output types
    test_cases = [
        {
            "name": "High Quality Output",
            "output": {
                "user_id": "test_user",
                "analysis_type": "portfolio_analysis",
                "risk_assessment": {"level": "moderate", "factors": ["diversification", "volatility"]},
                "diversification_score": 0.85,
                "recommendations": ["Rebalance portfolio", "Add international exposure", "Consider bonds"],
                "timestamp": datetime.now().isoformat(),
                "data_sources": ["market_data", "user_profile", "historical_data"],
                "calculations": {"portfolio_value": 50000, "risk_score": 0.6},
                "explanation": "Comprehensive analysis based on current market conditions",
                "summary": "Portfolio shows good diversification with moderate risk",
                "sources": ["Bloomberg", "Yahoo Finance", "SEC filings"],
                "verified": True
            }
        },
        {
            "name": "Medium Quality Output",
            "output": {
                "user_id": "test_user",
                "analysis_type": "portfolio_analysis",
                "risk_assessment": {"level": "moderate"},
                "diversification_score": 0.7,
                "recommendations": ["Rebalance portfolio"],
                "timestamp": datetime.now().isoformat()
            }
        },
        {
            "name": "Low Quality Output",
            "output": {
                "user_id": "test_user",
                "analysis_type": "portfolio_analysis",
                "risk_assessment": {},
                "recommendations": [],
                "timestamp": "2023-01-01"
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases):
        print(f"\nTesting {test_case['name']}:")
        
        assessment = quality_controller.assess_output_quality(
            agent_id="test-agent",
            output_id=f"test_case_{i}",
            output_type="portfolio_analysis",
            output_content=test_case["output"],
            user_id="test_user"
        )
        
        print(f"  Overall quality: {assessment.overall_quality.value}")
        print(f"  Metrics:")
        for metric, score in assessment.metrics.items():
            print(f"    {metric.value}: {score:.2f}")
        print(f"  Issues: {len(assessment.issues)}")
        print(f"  Recommendations: {len(assessment.recommendations)}")
    
    print("\nQuality metrics test completed!\n")


def test_quality_memory_integration():
    """Test quality controller integration with memory bank."""
    print("=== Testing Quality Memory Integration ===")
    
    # Create quality controller
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    quality_controller = ResearchQualityController(memory_bank, coordinator)
    
    # Create multiple assessments
    for i in range(3):
        test_output = {
            "user_id": "memory_test_user",
            "analysis_type": "portfolio_analysis",
            "risk_assessment": {"level": "moderate"},
            "diversification_score": 0.7 + (i * 0.1),
            "recommendations": [f"Recommendation {i+1}"],
            "timestamp": datetime.now().isoformat()
        }
        
        assessment = quality_controller.assess_output_quality(
            agent_id="memory-test-agent",
            output_id=f"memory_test_{i}",
            output_type="portfolio_analysis",
            output_content=test_output,
            user_id="memory_test_user"
        )
        print(f"Created assessment {i+1}: {assessment.overall_quality.value}")
    
    # Search for quality assessments in memory bank
    quality_memories = memory_bank.search_memories(
        user_id="memory_test_user",
        tags=["quality_assessment"],
        limit=10
    )
    print(f"Found {len(quality_memories)} quality assessments in memory bank")
    
    # Get quality history
    history = quality_controller.get_quality_history("memory_test_user")
    print(f"Quality history entries: {len(history)}")
    
    # Test agent performance report
    report = quality_controller.get_agent_performance_report("memory-test-agent")
    print(f"Agent performance report: {json.dumps(report, indent=2)}")
    
    print("Quality memory integration test completed!\n")


def main():
    """Run all quality controller tests."""
    print("Testing Research Quality Controller System")
    print("=" * 50)
    
    try:
        # Run tests
        test_quality_controller_basic_operations()
        test_quality_controller_integration()
        test_quality_optimization()
        test_quality_thresholds()
        test_quality_metrics()
        test_quality_memory_integration()
        
        print("SUCCESS: All quality controller tests completed successfully!")
        
    except Exception as e:
        print(f"ERROR: Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

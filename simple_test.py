"""
Simple test script for the Stock Agent system without Unicode characters.
"""
from master_agent import MasterAgent
from agents.user_sentiment_agent import UserSentimentAgent


def test_basic_functionality():
    """Test basic system functionality."""
    print("Testing Stock Agent System")
    print("=" * 40)
    
    # Initialize agents
    master_agent = MasterAgent()
    sentiment_agent = UserSentimentAgent()
    
    # Test user data
    user_id = "test_user_001"
    name = "John Doe"
    
    try:
        # Create user profile
        print("\n1. Creating user profile...")
        profile = master_agent.create_user_profile(
            user_id=user_id,
            name=name,
            age=35,
            income=75000,
            risk_level="moderate",
            experience_level="intermediate",
            investment_goals=["retirement", "wealth_building"],
            time_horizon_years=20,
            portfolio_value=25000,
            monthly_investment=1000,
            current_holdings=[
                {
                    "symbol": "AAPL",
                    "shares": 50,
                    "purchase_price": 150.00,
                    "current_price": 175.00,
                    "sector": "Technology"
                },
                {
                    "symbol": "MSFT",
                    "shares": 30,
                    "purchase_price": 300.00,
                    "current_price": 320.00,
                    "sector": "Technology"
                }
            ]
        )
        print(f"SUCCESS: Profile created for {profile.name}")
        
        # Add additional holding
        print("\n2. Adding additional stock holding...")
        success = master_agent.add_stock_holding(
            user_id=user_id,
            symbol="GOOGL",
            shares=10,
            purchase_price=2500.00,
            current_price=2600.00,
            sector="Technology"
        )
        print(f"SUCCESS: Added GOOGL holding: {success}")
        
        # Capture sentiment
        print("\n3. Capturing user sentiment...")
        sentiment = sentiment_agent.capture_sentiment_from_text(
            user_id=user_id,
            text_input="I'm feeling optimistic about the tech sector. The recent earnings reports look strong and I believe we're in a bull market. However, I'm concerned about inflation and potential interest rate hikes.",
            confidence_level=0.7
        )
        print(f"SUCCESS: Sentiment captured: {sentiment.market_sentiment} (confidence: {sentiment.confidence_level:.1%})")
        
        # Generate portfolio analysis
        print("\n4. Generating portfolio analysis...")
        analysis = master_agent.generate_basic_portfolio_analysis(user_id)
        print("SUCCESS: Analysis completed")
        print(f"   - Total value: ${analysis['portfolio_metrics']['total_value']:,.2f}")
        print(f"   - Number of holdings: {analysis['portfolio_metrics']['num_holdings']}")
        print(f"   - Diversification score: {analysis['diversification_score']:.1%}")
        print(f"   - Risk level: {analysis['risk_assessment']['level']}")
        
        # Get sentiment insights
        print("\n5. Getting sentiment insights...")
        insights = sentiment_agent.generate_sentiment_insights(user_id)
        print("SUCCESS: Insights generated")
        print(f"   - Current sentiment: {insights['current_sentiment']['market_outlook']}")
        print(f"   - Confidence: {insights['current_sentiment']['confidence']:.1%}")
        print(f"   - Main concerns: {', '.join(insights['current_sentiment']['main_concerns'])}")
        
        # Show recommendations
        if insights['recommendations']:
            print(f"   - Recommendations: {len(insights['recommendations'])} generated")
        
        # System status
        print("\n6. System status...")
        status = master_agent.get_system_status()
        print("SUCCESS: System operational")
        print(f"   - Total users: {status['total_users']}")
        print(f"   - Total analyses: {status['total_analyses']}")
        print(f"   - Total recommendations: {status['total_recommendations']}")
        
        print("\n" + "=" * 40)
        print("All tests completed successfully!")
        
    except Exception as e:
        print(f"\nERROR: Test failed: {str(e)}")
        raise


def test_data_persistence():
    """Test data persistence by creating and retrieving data."""
    print("\nTesting Data Persistence")
    print("=" * 40)
    
    master_agent = MasterAgent()
    
    # Create a test user
    user_id = "persistence_test_001"
    profile = master_agent.create_user_profile(
        user_id=user_id,
        name="Test User",
        age=30,
        income=60000,
        risk_level="conservative",
        experience_level="beginner",
        investment_goals=["retirement"],
        time_horizon_years=30,
        portfolio_value=10000,
        monthly_investment=500
    )
    
    # Retrieve the profile
    retrieved_profile = master_agent.get_user_profile(user_id)
    
    if retrieved_profile and retrieved_profile.name == "Test User":
        print("SUCCESS: Data persistence test passed")
    else:
        print("ERROR: Data persistence test failed")
    
    # Clean up
    master_agent.user_agent.delete_user_profile(user_id)


if __name__ == "__main__":
    try:
        test_basic_functionality()
        test_data_persistence()
        print("\nAll tests completed successfully!")
    except Exception as e:
        print(f"\nTest suite failed: {str(e)}")

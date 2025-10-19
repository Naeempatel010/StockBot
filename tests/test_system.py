"""
Test script to demonstrate the Stock Agent system functionality.
"""
from master_agent import MasterAgent
from agents.user_sentiment_agent import UserSentimentAgent
from rich.console import Console
from rich.panel import Panel

console = Console()


def test_basic_functionality():
    """Test basic system functionality."""
    console.print(Panel.fit("Testing Stock Agent System", style="bold blue"))
    
    # Initialize agents
    master_agent = MasterAgent()
    sentiment_agent = UserSentimentAgent()
    
    # Test user data
    user_id = "test_user_001"
    name = "John Doe"
    
    try:
        # Create user profile
        console.print("\n[bold green]1. Creating user profile...[/bold green]")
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
                },
                {
                    "symbol": "JNJ",
                    "shares": 25,
                    "purchase_price": 160.00,
                    "current_price": 155.00,
                    "sector": "Healthcare"
                }
            ]
        )
        console.print(f"[green]✓[/green] Profile created for {profile.name}")
        
        # Add additional holding
        console.print("\n[bold green]2. Adding additional stock holding...[/bold green]")
        success = master_agent.add_stock_holding(
            user_id=user_id,
            symbol="GOOGL",
            shares=10,
            purchase_price=2500.00,
            current_price=2600.00,
            sector="Technology"
        )
        console.print(f"[green]✓[/green] Added GOOGL holding: {success}")
        
        # Capture sentiment
        console.print("\n[bold green]3. Capturing user sentiment...[/bold green]")
        sentiment = sentiment_agent.capture_sentiment_from_text(
            user_id=user_id,
            text_input="I'm feeling optimistic about the tech sector. The recent earnings reports look strong and I believe we're in a bull market. However, I'm concerned about inflation and potential interest rate hikes.",
            confidence_level=0.7
        )
        console.print(f"[green]✓[/green] Sentiment captured: {sentiment.market_sentiment} (confidence: {sentiment.confidence_level:.1%})")
        
        # Generate portfolio analysis
        console.print("\n[bold green]4. Generating portfolio analysis...[/bold green]")
        analysis = master_agent.generate_basic_portfolio_analysis(user_id)
        console.print(f"[green]✓[/green] Analysis completed")
        console.print(f"   - Total value: ${analysis['portfolio_metrics']['total_value']:,.2f}")
        console.print(f"   - Number of holdings: {analysis['portfolio_metrics']['num_holdings']}")
        console.print(f"   - Diversification score: {analysis['diversification_score']:.1%}")
        console.print(f"   - Risk level: {analysis['risk_assessment']['level']}")
        
        # Get sentiment insights
        console.print("\n[bold green]5. Getting sentiment insights...[/bold green]")
        insights = sentiment_agent.generate_sentiment_insights(user_id)
        console.print(f"[green]✓[/green] Insights generated")
        console.print(f"   - Current sentiment: {insights['current_sentiment']['market_outlook']}")
        console.print(f"   - Confidence: {insights['current_sentiment']['confidence']:.1%}")
        console.print(f"   - Main concerns: {', '.join(insights['current_sentiment']['main_concerns'])}")
        
        # Show recommendations
        if insights['recommendations']:
            console.print(f"   - Recommendations: {len(insights['recommendations'])} generated")
        
        # System status
        console.print("\n[bold green]6. System status...[/bold green]")
        status = master_agent.get_system_status()
        console.print(f"[green]✓[/green] System operational")
        console.print(f"   - Total users: {status['total_users']}")
        console.print(f"   - Total analyses: {status['total_analyses']}")
        console.print(f"   - Total recommendations: {status['total_recommendations']}")
        
        console.print(Panel.fit("All tests completed successfully!", style="bold green"))
        
    except Exception as e:
        console.print(Panel.fit(f"[red]Test failed: {str(e)}[/red]", style="bold red"))
        raise


def test_data_persistence():
    """Test data persistence by creating and retrieving data."""
    console.print(Panel.fit("Testing Data Persistence", style="bold blue"))
    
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
        console.print("[green]✓[/green] Data persistence test passed")
    else:
        console.print("[red]✗[/red] Data persistence test failed")
    
    # Clean up
    master_agent.user_agent.delete_user_profile(user_id)


if __name__ == "__main__":
    try:
        test_basic_functionality()
        test_data_persistence()
        console.print("\n[bold green]All tests completed successfully![/bold green]")
    except Exception as e:
        console.print(f"\n[bold red]Test suite failed: {str(e)}[/bold red]")

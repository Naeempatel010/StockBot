"""
Simple demonstration of MCP servers for the Stock Agent system.
"""
import asyncio
import json
from pathlib import Path
import sys

# Add the project root to the path
sys.path.append(str(Path(__file__).parent))

from mcp_servers.user_agent_mcp import UserAgentMCPServer
from mcp_servers.sentiment_agent_mcp import SentimentAgentMCPServer
from mcp_servers.master_agent_mcp import MasterAgentMCPServer


def demo_user_agent():
    """Demonstrate UserAgent MCP server functionality."""
    print("=" * 60)
    print("USER AGENT MCP SERVER DEMO")
    print("=" * 60)
    
    try:
        # Create server instance
        server = UserAgentMCPServer()
        print("[green]UserAgent MCP server created successfully[/green]")
        
        # Test user agent directly
        user_agent = server.user_agent
        
        # Create a test user
        test_user_id = "mcp_demo_user_001"
        profile = user_agent.create_user_profile(
            user_id=test_user_id,
            name="MCP Demo User",
            age=30,
            income=70000,
            risk_level="moderate",
            experience_level="intermediate",
            investment_goals=["retirement", "wealth_building"],
            time_horizon_years=20,
            portfolio_value=30000,
            monthly_investment=1200
        )
        print(f"[green]Created user profile: {profile.name}[/green]")
        
        # Add a stock holding
        success = user_agent.add_stock_holding(
            user_id=test_user_id,
            symbol="DEMO",
            shares=100,
            purchase_price=100.0,
            current_price=110.0,
            sector="Technology"
        )
        print(f"[green]Added stock holding: {success}[/green]")
        
        # Get portfolio summary
        summary = user_agent.get_portfolio_summary(test_user_id)
        print(f"[green]Portfolio summary generated[/green]")
        print(f"  - Total value: ${summary['metrics']['total_value']:,.2f}")
        print(f"  - Holdings: {summary['metrics']['num_holdings']}")
        
        # Clean up
        user_agent.delete_user_profile(test_user_id)
        print("[green]Demo user cleaned up[/green]")
        
        return True
        
    except Exception as e:
        print(f"[red]UserAgent demo failed: {str(e)}[/red]")
        return False


def demo_sentiment_agent():
    """Demonstrate SentimentAgent MCP server functionality."""
    print("\n" + "=" * 60)
    print("SENTIMENT AGENT MCP SERVER DEMO")
    print("=" * 60)
    
    try:
        # Create server instance
        server = SentimentAgentMCPServer()
        print("[green]SentimentAgent MCP server created successfully[/green]")
        
        # Test sentiment agent directly
        sentiment_agent = server.sentiment_agent
        
        # Create test user
        test_user_id = "mcp_demo_user_002"
        
        # Capture sentiment from text
        sentiment = sentiment_agent.capture_sentiment_from_text(
            user_id=test_user_id,
            text_input="I'm feeling very optimistic about the market. The recent earnings reports look strong and I believe we're in a bull market. However, I'm concerned about inflation and potential interest rate hikes."
        )
        print(f"[green]Captured sentiment: {sentiment.market_sentiment} (confidence: {sentiment.confidence_level:.1%})[/green]")
        print(f"  - Concerns: {', '.join(sentiment.concerns)}")
        
        # Get sentiment insights
        insights = sentiment_agent.generate_sentiment_insights(test_user_id)
        print(f"[green]Generated sentiment insights[/green]")
        print(f"  - Current sentiment: {insights['current_sentiment']['market_outlook']}")
        print(f"  - Confidence: {insights['current_sentiment']['confidence']:.1%}")
        
        # Get sentiment trend
        trend = sentiment_agent.get_sentiment_trend(test_user_id, 30)
        if "error" not in trend:
            print(f"[green]Sentiment trend analysis completed[/green]")
            print(f"  - Total entries: {trend['total_entries']}")
            print(f"  - Dominant sentiment: {trend['dominant_sentiment']}")
        
        return True
        
    except Exception as e:
        print(f"[red]SentimentAgent demo failed: {str(e)}[/red]")
        return False


def demo_master_agent():
    """Demonstrate MasterAgent MCP server functionality."""
    print("\n" + "=" * 60)
    print("MASTER AGENT MCP SERVER DEMO")
    print("=" * 60)
    
    try:
        # Create server instance
        server = MasterAgentMCPServer()
        print("[green]MasterAgent MCP server created successfully[/green]")
        
        # Test master agent directly
        master_agent = server.master_agent
        
        # Create test user
        test_user_id = "mcp_demo_user_003"
        profile = master_agent.create_user_profile(
            user_id=test_user_id,
            name="Master Demo User",
            age=35,
            income=80000,
            risk_level="aggressive",
            experience_level="advanced",
            investment_goals=["wealth_building", "speculation"],
            time_horizon_years=15,
            portfolio_value=50000,
            monthly_investment=2000,
            current_holdings=[
                {
                    "symbol": "DEMO1",
                    "shares": 200,
                    "purchase_price": 50.0,
                    "current_price": 60.0,
                    "sector": "Technology"
                },
                {
                    "symbol": "DEMO2",
                    "shares": 100,
                    "purchase_price": 100.0,
                    "current_price": 95.0,
                    "sector": "Healthcare"
                }
            ]
        )
        print(f"[green]Created user profile: {profile.name}[/green]")
        
        # Generate portfolio analysis
        analysis = master_agent.generate_basic_portfolio_analysis(test_user_id)
        print(f"[green]Generated portfolio analysis[/green]")
        print(f"  - Total value: ${analysis['portfolio_metrics']['total_value']:,.2f}")
        print(f"  - Risk level: {analysis['risk_assessment']['level']}")
        print(f"  - Diversification score: {analysis['diversification_score']:.1%}")
        
        # Get system status
        status = master_agent.get_system_status()
        print(f"[green]System status retrieved[/green]")
        print(f"  - Total users: {status['total_users']}")
        print(f"  - Total analyses: {status['total_analyses']}")
        
        # Generate comprehensive report
        report = master_agent.generate_comprehensive_report(
            user_id=test_user_id,
            include_sentiment=False,  # Skip sentiment to avoid dependency
            include_recommendations=True
        )
        print(f"[green]Comprehensive report generated[/green]")
        
        # Clean up
        master_agent.user_agent.delete_user_profile(test_user_id)
        print("[green]Demo user cleaned up[/green]")
        
        return True
        
    except Exception as e:
        print(f"[red]MasterAgent demo failed: {str(e)}[/red]")
        return False


def main():
    """Run all MCP server demonstrations."""
    print("MCP SERVERS DEMONSTRATION")
    print("=" * 60)
    print("This demo shows that all MCP servers can be instantiated")
    print("and their underlying agents work correctly.")
    print("=" * 60)
    
    results = []
    
    # Demo each server
    results.append(("UserAgent", demo_user_agent()))
    results.append(("SentimentAgent", demo_sentiment_agent()))
    results.append(("MasterAgent", demo_master_agent()))
    
    # Summary
    print("\n" + "=" * 60)
    print("DEMONSTRATION SUMMARY")
    print("=" * 60)
    
    passed = 0
    for name, success in results:
        status = "PASSED" if success else "FAILED"
        print(f"{name:15} MCP Server: {status}")
        if success:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} servers working correctly")
    
    if passed == len(results):
        print("\n[green]All MCP servers are working correctly![/green]")
        print("\nThe MCP servers are ready to be used with MCP clients.")
        print("Each server exposes tools that can be called via the MCP protocol.")
    else:
        print(f"\n[yellow]{len(results) - passed} servers need attention.[/yellow]")
    
    return passed == len(results)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

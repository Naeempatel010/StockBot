"""
CLI interface for the Stock Agent system.
Provides interactive command-line interface for user interaction and testing.
"""
import typer
from typing import Optional, List
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm, IntPrompt, FloatPrompt
from rich import print as rprint
from datetime import datetime

from master_agent import MasterAgent
from agents.user_sentiment_agent import UserSentimentAgent
from models import RiskLevel, ExperienceLevel, InvestmentGoal

app = typer.Typer(help="Stock Agent - AI-driven investment portfolio management")
console = Console()

# Global instances
master_agent = MasterAgent()
sentiment_agent = UserSentimentAgent()


@app.command()
def create_profile():
    """Create a new user profile."""
    console.print(Panel.fit("Create New User Profile", style="bold blue"))
    
    user_id = Prompt.ask("User ID")
    name = Prompt.ask("Full Name")
    age = IntPrompt.ask("Age", default=30)
    income = FloatPrompt.ask("Annual Income ($)", default=50000)
    
    # Risk level selection
    console.print("\nRisk Level Options:")
    for i, level in enumerate(RiskLevel, 1):
        console.print(f"{i}. {level.value.title()}")
    risk_choice = IntPrompt.ask("Select risk level (1-3)", default=2)
    risk_level = list(RiskLevel)[risk_choice - 1].value
    
    # Experience level selection
    console.print("\nExperience Level Options:")
    for i, level in enumerate(ExperienceLevel, 1):
        console.print(f"{i}. {level.value.title()}")
    exp_choice = IntPrompt.ask("Select experience level (1-3)", default=2)
    experience_level = list(ExperienceLevel)[exp_choice - 1].value
    
    # Investment goals
    console.print("\nInvestment Goals (select multiple, press Enter when done):")
    for i, goal in enumerate(InvestmentGoal, 1):
        console.print(f"{i}. {goal.value.replace('_', ' ').title()}")
    
    goals = []
    while True:
        goal_choice = Prompt.ask("Select goal (1-5) or press Enter to finish", default="")
        if not goal_choice:
            break
        try:
            goal_idx = int(goal_choice) - 1
            if 0 <= goal_idx < len(InvestmentGoal):
                goal = list(InvestmentGoal)[goal_idx].value
                if goal not in goals:
                    goals.append(goal)
                    console.print(f"Added: {goal.replace('_', ' ').title()}")
        except ValueError:
            console.print("Invalid choice, please try again")
    
    if not goals:
        goals = ["wealth_building"]  # Default goal
    
    time_horizon = IntPrompt.ask("Investment time horizon (years)", default=10)
    portfolio_value = FloatPrompt.ask("Current portfolio value ($)", default=10000)
    monthly_investment = FloatPrompt.ask("Monthly investment amount ($)", default=500)
    
    # Optional holdings
    add_holdings = Confirm.ask("Add current stock holdings?", default=False)
    holdings = []
    if add_holdings:
        while True:
            symbol = Prompt.ask("Stock symbol (or press Enter to finish)", default="")
            if not symbol:
                break
            shares = FloatPrompt.ask(f"Number of shares for {symbol}")
            purchase_price = FloatPrompt.ask(f"Purchase price per share for {symbol}")
            current_price = FloatPrompt.ask(f"Current price per share for {symbol} (optional)", default=0)
            sector = Prompt.ask(f"Sector for {symbol} (optional)", default="")
            
            holding = {
                "symbol": symbol,
                "shares": shares,
                "purchase_price": purchase_price,
                "current_price": current_price if current_price > 0 else None,
                "sector": sector if sector else None
            }
            holdings.append(holding)
    
    try:
        profile = master_agent.create_user_profile(
            user_id=user_id,
            name=name,
            age=age,
            income=income,
            risk_level=risk_level,
            experience_level=experience_level,
            investment_goals=goals,
            time_horizon_years=time_horizon,
            portfolio_value=portfolio_value,
            monthly_investment=monthly_investment,
            current_holdings=holdings
        )
        
        console.print(Panel.fit(f"✅ Profile created successfully for {name}!", style="bold green"))
        
    except Exception as e:
        console.print(Panel.fit(f"❌ Error creating profile: {str(e)}", style="bold red"))


@app.command()
def view_profile(user_id: str):
    """View user profile and portfolio summary."""
    profile = master_agent.get_user_profile(user_id)
    if not profile:
        console.print(Panel.fit(f"❌ User {user_id} not found", style="bold red"))
        return
    
    # Basic info
    info_table = Table(title=f"Profile: {profile.name}")
    info_table.add_column("Field", style="cyan")
    info_table.add_column("Value", style="magenta")
    
    info_table.add_row("User ID", profile.user_id)
    info_table.add_row("Name", profile.name)
    info_table.add_row("Age", str(profile.age))
    info_table.add_row("Income", f"${profile.income:,.2f}")
    info_table.add_row("Risk Level", profile.risk_level.value.title())
    info_table.add_row("Experience", profile.experience_level.value.title())
    info_table.add_row("Time Horizon", f"{profile.time_horizon_years} years")
    info_table.add_row("Portfolio Value", f"${profile.portfolio_value:,.2f}")
    info_table.add_row("Monthly Investment", f"${profile.monthly_investment:,.2f}")
    
    goals_str = ", ".join([goal.value.replace('_', ' ').title() for goal in profile.investment_goals])
    info_table.add_row("Investment Goals", goals_str)
    
    console.print(info_table)
    
    # Portfolio holdings
    if profile.current_holdings:
        holdings_table = Table(title="Current Holdings")
        holdings_table.add_column("Symbol", style="cyan")
        holdings_table.add_column("Shares", style="green")
        holdings_table.add_column("Purchase Price", style="yellow")
        holdings_table.add_column("Current Price", style="yellow")
        holdings_table.add_column("Sector", style="blue")
        
        for holding in profile.current_holdings:
            current_price = f"${holding.current_price:.2f}" if holding.current_price else "N/A"
            holdings_table.add_row(
                holding.symbol,
                f"{holding.shares:.2f}",
                f"${holding.purchase_price:.2f}",
                current_price,
                holding.sector or "N/A"
            )
        
        console.print(holdings_table)
    
    # Portfolio metrics
    metrics = profile.calculate_portfolio_metrics()
    metrics_table = Table(title="Portfolio Metrics")
    metrics_table.add_column("Metric", style="cyan")
    metrics_table.add_column("Value", style="magenta")
    
    metrics_table.add_row("Total Value", f"${metrics['total_value']:,.2f}")
    metrics_table.add_row("Number of Holdings", str(metrics['num_holdings']))
    metrics_table.add_row("Largest Holding Weight", f"{metrics['largest_holding_weight']:.1%}")
    
    if metrics['sector_diversification']:
        for sector, weight in metrics['sector_diversification'].items():
            metrics_table.add_row(f"{sector} Weight", f"{weight:.1%}")
    
    console.print(metrics_table)


@app.command()
def add_holding(user_id: str):
    """Add a stock holding to user's portfolio."""
    profile = master_agent.get_user_profile(user_id)
    if not profile:
        console.print(Panel.fit(f"❌ User {user_id} not found", style="bold red"))
        return
    
    console.print(Panel.fit(f"Add Stock Holding for {profile.name}", style="bold blue"))
    
    symbol = Prompt.ask("Stock symbol").upper()
    shares = FloatPrompt.ask("Number of shares")
    purchase_price = FloatPrompt.ask("Purchase price per share")
    current_price = FloatPrompt.ask("Current price per share (optional)", default=0)
    sector = Prompt.ask("Sector (optional)", default="")
    
    success = master_agent.add_stock_holding(
        user_id=user_id,
        symbol=symbol,
        shares=shares,
        purchase_price=purchase_price,
        current_price=current_price if current_price > 0 else None,
        sector=sector if sector else None
    )
    
    if success:
        console.print(Panel.fit(f"✅ Added {shares} shares of {symbol}", style="bold green"))
    else:
        console.print(Panel.fit(f"❌ Failed to add holding", style="bold red"))


@app.command()
def capture_sentiment(user_id: str):
    """Capture user sentiment and market outlook."""
    profile = master_agent.get_user_profile(user_id)
    if not profile:
        console.print(Panel.fit(f"❌ User {user_id} not found", style="bold red"))
        return
    
    console.print(Panel.fit(f"Capture Sentiment for {profile.name}", style="bold blue"))
    
    # Market sentiment
    console.print("\nMarket Sentiment:")
    console.print("1. Bullish (optimistic)")
    console.print("2. Bearish (pessimistic)")
    console.print("3. Neutral")
    
    sentiment_choice = IntPrompt.ask("Select sentiment (1-3)", default=3)
    sentiment_map = {1: "bullish", 2: "bearish", 3: "neutral"}
    market_sentiment = sentiment_map[sentiment_choice]
    
    confidence = FloatPrompt.ask("Confidence level (0-1)", default=0.5)
    
    # Natural language input
    text_input = Prompt.ask("Describe your current feelings about the market (optional)", default="")
    
    # Concerns
    concerns = []
    add_concerns = Confirm.ask("Add specific concerns?", default=False)
    if add_concerns:
        while True:
            concern = Prompt.ask("Enter concern (or press Enter to finish)", default="")
            if not concern:
                break
            concerns.append(concern)
    
    try:
        if text_input:
            sentiment = sentiment_agent.capture_sentiment_from_text(
                user_id=user_id,
                text_input=text_input,
                confidence_level=confidence
            )
        else:
            sentiment = sentiment_agent.capture_sentiment(
                user_id=user_id,
                market_sentiment=market_sentiment,
                confidence_level=confidence,
                concerns=concerns
            )
        
        console.print(Panel.fit("✅ Sentiment captured successfully!", style="bold green"))
        
        # Show captured sentiment
        sentiment_table = Table(title="Captured Sentiment")
        sentiment_table.add_column("Field", style="cyan")
        sentiment_table.add_column("Value", style="magenta")
        
        sentiment_table.add_row("Market Sentiment", sentiment.market_sentiment.title())
        sentiment_table.add_row("Confidence", f"{sentiment.confidence_level:.1%}")
        sentiment_table.add_row("Concerns", ", ".join(sentiment.concerns) if sentiment.concerns else "None")
        sentiment_table.add_row("Risk Tolerance Change", f"{sentiment.risk_tolerance_change:.2f}" if sentiment.risk_tolerance_change else "None")
        
        console.print(sentiment_table)
        
    except Exception as e:
        console.print(Panel.fit(f"❌ Error capturing sentiment: {str(e)}", style="bold red"))


@app.command()
def analyze_portfolio(user_id: str):
    """Generate portfolio analysis for a user."""
    profile = master_agent.get_user_profile(user_id)
    if not profile:
        console.print(Panel.fit(f"❌ User {user_id} not found", style="bold red"))
        return
    
    console.print(Panel.fit(f"Analyzing Portfolio for {profile.name}", style="bold blue"))
    
    try:
        analysis = master_agent.generate_basic_portfolio_analysis(user_id)
        
        # Display analysis results
        analysis_table = Table(title="Portfolio Analysis")
        analysis_table.add_column("Metric", style="cyan")
        analysis_table.add_column("Value", style="magenta")
        
        metrics = analysis['portfolio_metrics']
        analysis_table.add_row("Total Portfolio Value", f"${metrics['total_value']:,.2f}")
        analysis_table.add_row("Number of Holdings", str(metrics['num_holdings']))
        analysis_table.add_row("Diversification Score", f"{analysis['diversification_score']:.1%}")
        
        risk_assessment = analysis['risk_assessment']
        analysis_table.add_row("Risk Level", risk_assessment['level'].title())
        analysis_table.add_row("User Risk Tolerance", risk_assessment['user_risk_tolerance'].title())
        
        console.print(analysis_table)
        
        # Risk factors
        if risk_assessment['factors']:
            console.print("\n[bold yellow]Risk Factors:[/bold yellow]")
            for factor in risk_assessment['factors']:
                console.print(f"• {factor}")
        
        # Recommendations
        if analysis['recommendations']:
            console.print("\n[bold green]Recommendations:[/bold green]")
            for rec in analysis['recommendations']:
                console.print(f"• {rec}")
        
    except Exception as e:
        console.print(Panel.fit(f"❌ Error analyzing portfolio: {str(e)}", style="bold red"))


@app.command()
def sentiment_insights(user_id: str):
    """Get sentiment insights and trends for a user."""
    profile = master_agent.get_user_profile(user_id)
    if not profile:
        console.print(Panel.fit(f"❌ User {user_id} not found", style="bold red"))
        return
    
    console.print(Panel.fit(f"Sentiment Insights for {profile.name}", style="bold blue"))
    
    try:
        insights = sentiment_agent.generate_sentiment_insights(user_id)
        
        if "error" in insights:
            console.print(Panel.fit(f"❌ {insights['error']}", style="bold red"))
            return
        
        # Current sentiment
        current = insights['current_sentiment']
        sentiment_table = Table(title="Current Sentiment")
        sentiment_table.add_column("Field", style="cyan")
        sentiment_table.add_column("Value", style="magenta")
        
        sentiment_table.add_row("Market Outlook", current['market_outlook'].title())
        sentiment_table.add_row("Confidence", f"{current['confidence']:.1%}")
        sentiment_table.add_row("Main Concerns", ", ".join(current['main_concerns']) if current['main_concerns'] else "None")
        
        console.print(sentiment_table)
        
        # Trend analysis
        trend = insights['trend_analysis']
        if "error" not in trend:
            trend_table = Table(title="Trend Analysis (Last 30 Days)")
            trend_table.add_column("Metric", style="cyan")
            trend_table.add_column("Value", style="magenta")
            
            trend_table.add_row("Total Entries", str(trend['total_entries']))
            trend_table.add_row("Dominant Sentiment", trend['dominant_sentiment'].title())
            trend_table.add_row("Average Confidence", f"{trend['average_confidence']:.1%}")
            
            if trend['top_concerns']:
                trend_table.add_row("Top Concerns", ", ".join(trend['top_concerns']))
            
            console.print(trend_table)
        
        # Recommendations
        if insights['recommendations']:
            console.print("\n[bold green]Sentiment-Based Recommendations:[/bold green]")
            for rec in insights['recommendations']:
                console.print(f"• {rec}")
        
    except Exception as e:
        console.print(Panel.fit(f"❌ Error getting sentiment insights: {str(e)}", style="bold red"))


@app.command()
def list_users():
    """List all users in the system."""
    users = master_agent.user_agent.list_all_users()
    
    if not users:
        console.print(Panel.fit("No users found", style="bold yellow"))
        return
    
    users_table = Table(title="All Users")
    users_table.add_column("User ID", style="cyan")
    users_table.add_column("Name", style="magenta")
    users_table.add_column("Risk Level", style="green")
    users_table.add_column("Portfolio Value", style="yellow")
    
    for user_id in users:
        profile = master_agent.get_user_profile(user_id)
        if profile:
            users_table.add_row(
                user_id,
                profile.name,
                profile.risk_level.value.title(),
                f"${profile.portfolio_value:,.2f}"
            )
    
    console.print(users_table)


@app.command()
def system_status():
    """Show system status and statistics."""
    status = master_agent.get_system_status()
    
    status_table = Table(title="System Status")
    status_table.add_column("Metric", style="cyan")
    status_table.add_column("Value", style="magenta")
    
    status_table.add_row("Total Users", str(status['total_users']))
    status_table.add_row("Total Analyses", str(status['total_analyses']))
    status_table.add_row("Total Recommendations", str(status['total_recommendations']))
    status_table.add_row("Last Updated", status['last_updated'])
    
    console.print(status_table)
    
    # Data files status
    files_table = Table(title="Data Files Status")
    files_table.add_column("File", style="cyan")
    files_table.add_column("Status", style="magenta")
    
    for file_name, exists in status['data_files'].items():
        status_text = "[green]Exists[/green]" if exists else "[red]Missing[/red]"
        files_table.add_row(file_name, status_text)
    
    console.print(files_table)


if __name__ == "__main__":
    app()

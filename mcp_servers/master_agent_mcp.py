"""
MCP Server for MasterAgent - Provides orchestration and analysis tools.
"""
import asyncio
import json
from typing import Any, Dict, List, Optional
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Import our existing MasterAgent
import sys
sys.path.append(str(Path(__file__).parent.parent))
from master_agent import MasterAgent


class MasterAgentMCPServer:
    """MCP Server for MasterAgent functionality."""
    
    def __init__(self):
        self.server = Server("master-agent")
        self.master_agent = MasterAgent()
        self._setup_tools()
    
    def _setup_tools(self):
        """Setup MCP tools for master agent operations."""
        
        @self.server.list_tools()
        def list_tools() -> List[Tool]:
            """List available tools for master agent operations."""
            return [
                Tool(
                    name="create_user_profile",
                    description="Create a new user profile through the master agent",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "Unique user identifier"
                            },
                            "name": {
                                "type": "string",
                                "description": "User's full name"
                            },
                            "age": {
                                "type": "integer",
                                "description": "User's age (18-100)",
                                "minimum": 18,
                                "maximum": 100
                            },
                            "income": {
                                "type": "number",
                                "description": "Annual income in USD",
                                "minimum": 0
                            },
                            "risk_level": {
                                "type": "string",
                                "enum": ["conservative", "moderate", "aggressive"],
                                "description": "Risk tolerance level"
                            },
                            "experience_level": {
                                "type": "string",
                                "enum": ["beginner", "intermediate", "advanced"],
                                "description": "Investment experience level"
                            },
                            "investment_goals": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                    "enum": ["retirement", "wealth_building", "income_generation", "capital_preservation", "speculation"]
                                },
                                "description": "List of investment goals"
                            },
                            "time_horizon_years": {
                                "type": "integer",
                                "description": "Investment time horizon in years",
                                "minimum": 1,
                                "maximum": 50
                            },
                            "portfolio_value": {
                                "type": "number",
                                "description": "Current total portfolio value in USD",
                                "minimum": 0
                            },
                            "monthly_investment": {
                                "type": "number",
                                "description": "Monthly investment amount in USD",
                                "minimum": 0
                            },
                            "current_holdings": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "symbol": {"type": "string", "description": "Stock ticker symbol"},
                                        "shares": {"type": "number", "description": "Number of shares", "minimum": 0},
                                        "purchase_price": {"type": "number", "description": "Purchase price per share", "minimum": 0},
                                        "current_price": {"type": "number", "description": "Current market price", "minimum": 0},
                                        "sector": {"type": "string", "description": "Stock sector/industry"}
                                    },
                                    "required": ["symbol", "shares", "purchase_price"]
                                },
                                "description": "Current stock holdings (optional)"
                            },
                            "constraints": {
                                "type": "object",
                                "properties": {
                                    "max_single_stock_weight": {"type": "number", "minimum": 0, "maximum": 1},
                                    "min_diversification_stocks": {"type": "integer", "minimum": 1},
                                    "max_sector_weight": {"type": "number", "minimum": 0, "maximum": 1},
                                    "exclude_sectors": {"type": "array", "items": {"type": "string"}},
                                    "exclude_stocks": {"type": "array", "items": {"type": "string"}},
                                    "max_portfolio_volatility": {"type": "number", "minimum": 0}
                                },
                                "description": "Portfolio constraints (optional)"
                            }
                        },
                        "required": ["user_id", "name", "age", "income", "risk_level", "experience_level", "investment_goals", "time_horizon_years", "portfolio_value", "monthly_investment"]
                    }
                ),
                Tool(
                    name="generate_portfolio_analysis",
                    description="Generate comprehensive portfolio analysis for a user",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            }
                        },
                        "required": ["user_id"]
                    }
                ),
                Tool(
                    name="get_portfolio_summary",
                    description="Get comprehensive portfolio summary with metrics",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            }
                        },
                        "required": ["user_id"]
                    }
                ),
                Tool(
                    name="add_stock_holding",
                    description="Add a stock holding to user's portfolio",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "symbol": {
                                "type": "string",
                                "description": "Stock ticker symbol"
                            },
                            "shares": {
                                "type": "number",
                                "description": "Number of shares",
                                "minimum": 0
                            },
                            "purchase_price": {
                                "type": "number",
                                "description": "Purchase price per share",
                                "minimum": 0
                            },
                            "current_price": {
                                "type": "number",
                                "description": "Current market price (optional)",
                                "minimum": 0
                            },
                            "sector": {
                                "type": "string",
                                "description": "Stock sector (optional)"
                            }
                        },
                        "required": ["user_id", "symbol", "shares", "purchase_price"]
                    }
                ),
                Tool(
                    name="remove_stock_holding",
                    description="Remove a stock holding from user's portfolio",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "symbol": {
                                "type": "string",
                                "description": "Stock ticker symbol to remove"
                            }
                        },
                        "required": ["user_id", "symbol"]
                    }
                ),
                Tool(
                    name="get_analysis_history",
                    description="Get analysis history for a user",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            }
                        },
                        "required": ["user_id"]
                    }
                ),
                Tool(
                    name="get_recommendation_history",
                    description="Get recommendation history for a user",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            }
                        },
                        "required": ["user_id"]
                    }
                ),
                Tool(
                    name="get_latest_recommendations",
                    description="Get latest recommendations for a user",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of recommendations to return",
                                "minimum": 1,
                                "default": 5
                            }
                        },
                        "required": ["user_id"]
                    }
                ),
                Tool(
                    name="get_system_status",
                    description="Get overall system status and statistics",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="list_all_users",
                    description="Get list of all user IDs in the system",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="generate_comprehensive_report",
                    description="Generate a comprehensive report combining profile, portfolio, and sentiment data",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "include_sentiment": {
                                "type": "boolean",
                                "description": "Include sentiment analysis in report",
                                "default": true
                            },
                            "include_recommendations": {
                                "type": "boolean",
                                "description": "Include recommendations in report",
                                "default": true
                            }
                        },
                        "required": ["user_id"]
                    }
                )
            ]
        
        @self.server.call_tool()
        def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls for master agent operations."""
            try:
                if name == "create_user_profile":
                    profile = self.master_agent.create_user_profile(**arguments)
                    return [TextContent(
                        type="text",
                        text=f"User profile created successfully:\n{json.dumps(profile.dict(), indent=2, default=str)}"
                    )]
                
                elif name == "generate_portfolio_analysis":
                    analysis = self.master_agent.generate_basic_portfolio_analysis(arguments["user_id"])
                    return [TextContent(
                        type="text",
                        text=f"Portfolio analysis generated:\n{json.dumps(analysis, indent=2, default=str)}"
                    )]
                
                elif name == "get_portfolio_summary":
                    summary = self.master_agent.get_portfolio_summary(arguments["user_id"])
                    if summary:
                        return [TextContent(
                            type="text",
                            text=f"Portfolio summary:\n{json.dumps(summary, indent=2, default=str)}"
                        )]
                    else:
                        return [TextContent(
                            type="text",
                            text=f"Portfolio summary not found for user: {arguments['user_id']}"
                        )]
                
                elif name == "add_stock_holding":
                    success = self.master_agent.add_stock_holding(**arguments)
                    return [TextContent(
                        type="text",
                        text=f"Stock holding {'added successfully' if success else 'failed to add'}"
                    )]
                
                elif name == "remove_stock_holding":
                    success = self.master_agent.remove_stock_holding(**arguments)
                    return [TextContent(
                        type="text",
                        text=f"Stock holding {'removed successfully' if success else 'failed to remove'}"
                    )]
                
                elif name == "get_analysis_history":
                    history = self.master_agent.get_analysis_history(arguments["user_id"])
                    return [TextContent(
                        type="text",
                        text=f"Analysis history:\n{json.dumps(history, indent=2, default=str)}"
                    )]
                
                elif name == "get_recommendation_history":
                    history = self.master_agent.get_recommendation_history(arguments["user_id"])
                    return [TextContent(
                        type="text",
                        text=f"Recommendation history:\n{json.dumps(history, indent=2, default=str)}"
                    )]
                
                elif name == "get_latest_recommendations":
                    recommendations = self.master_agent.get_latest_recommendations(
                        arguments["user_id"], 
                        arguments.get("limit", 5)
                    )
                    return [TextContent(
                        type="text",
                        text=f"Latest recommendations:\n{json.dumps(recommendations, indent=2, default=str)}"
                    )]
                
                elif name == "get_system_status":
                    status = self.master_agent.get_system_status()
                    return [TextContent(
                        type="text",
                        text=f"System status:\n{json.dumps(status, indent=2, default=str)}"
                    )]
                
                elif name == "list_all_users":
                    users = self.master_agent.user_agent.list_all_users()
                    return [TextContent(
                        type="text",
                        text=f"All users: {json.dumps(users, indent=2)}"
                    )]
                
                elif name == "generate_comprehensive_report":
                    user_id = arguments["user_id"]
                    include_sentiment = arguments.get("include_sentiment", True)
                    include_recommendations = arguments.get("include_recommendations", True)
                    
                    # Get profile
                    profile = self.master_agent.get_user_profile(user_id)
                    if not profile:
                        return [TextContent(
                            type="text",
                            text=f"User profile not found: {user_id}"
                        )]
                    
                    # Get portfolio summary
                    portfolio_summary = self.master_agent.get_portfolio_summary(user_id)
                    
                    # Get portfolio analysis
                    analysis = self.master_agent.generate_basic_portfolio_analysis(user_id)
                    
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
                        recommendations = self.master_agent.get_latest_recommendations(user_id, 10)
                        report["recommendations"] = recommendations
                    
                    return [TextContent(
                        type="text",
                        text=f"Comprehensive report:\n{json.dumps(report, indent=2, default=str)}"
                    )]
                
                else:
                    return [TextContent(
                        type="text",
                        text=f"Unknown tool: {name}"
                    )]
            
            except Exception as e:
                return [TextContent(
                    type="text",
                    text=f"Error executing tool {name}: {str(e)}"
                )]
    
    async def run(self):
        """Run the MCP server."""
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


async def main():
    """Main entry point for the MasterAgent MCP server."""
    server = MasterAgentMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())

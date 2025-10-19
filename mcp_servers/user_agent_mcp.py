"""
MCP Server for UserAgent - Provides user profile management tools.
"""
import asyncio
import json
from typing import Any, Dict, List, Optional
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Import our existing UserAgent
import sys
sys.path.append(str(Path(__file__).parent.parent))
from agents.user_agent import UserAgent
from models import RiskLevel, ExperienceLevel, InvestmentGoal
from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator


class UserAgentMCPServer:
    """MCP Server for UserAgent functionality."""
    
    def __init__(self):
        self.server = Server("user-agent")
        self.user_agent = UserAgent()
        self._setup_tools()
    
    def _setup_tools(self):
        """Setup MCP tools for user agent operations."""
        
        @self.server.list_tools()
        def list_tools() -> List[Tool]:
            """List available tools for user management."""
            return [
                Tool(
                    name="create_user_profile",
                    description="Create a new user profile with investment preferences and constraints",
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
                    name="get_user_profile",
                    description="Retrieve user profile by ID",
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
                    name="update_user_profile",
                    description="Update user profile with new data",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "updates": {
                                "type": "object",
                                "description": "Fields to update (name, age, income, risk_level, etc.)"
                            }
                        },
                        "required": ["user_id", "updates"]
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
                    name="list_all_users",
                    description="Get list of all user IDs in the system",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
            Tool(
                name="delete_user_profile",
                description="Delete a user profile",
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
                name="get_user_context_from_other_agents",
                description="Get comprehensive user context from other agents",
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
                name="request_sentiment_analysis",
                description="Request sentiment analysis for a user from the sentiment agent",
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
                name="request_portfolio_analysis",
                description="Request portfolio analysis for a user from the master agent",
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
                name="search_memory_bank",
                description="Search the memory bank for stored context and data",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "user_id": {
                            "type": "string",
                            "description": "User identifier to search for"
                        },
                        "memory_type": {
                            "type": "string",
                            "description": "Type of memory to search for",
                            "enum": ["user_profile", "portfolio_data", "sentiment_data", "analysis_result", "recommendation", "market_data", "context", "shared_knowledge"]
                        },
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Tags to search for"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Maximum number of results",
                            "default": 10
                        }
                    },
                    "required": []
                }
            ),
            Tool(
                name="get_memory_bank_stats",
                description="Get statistics about the memory bank",
                inputSchema={
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            )
        ]
        
        @self.server.call_tool()
        def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls for user agent operations."""
            try:
                if name == "create_user_profile":
                    result = self.user_agent.create_user_profile(**arguments)
                    return [TextContent(
                        type="text",
                        text=f"User profile created successfully:\n{json.dumps(result.dict(), indent=2, default=str)}"
                    )]
                
                elif name == "get_user_profile":
                    profile = self.user_agent.get_user_profile(arguments["user_id"])
                    if profile:
                        return [TextContent(
                            type="text",
                            text=f"User profile found:\n{json.dumps(profile.dict(), indent=2, default=str)}"
                        )]
                    else:
                        return [TextContent(
                            type="text",
                            text=f"User profile not found for ID: {arguments['user_id']}"
                        )]
                
                elif name == "update_user_profile":
                    profile = self.user_agent.update_user_profile(
                        arguments["user_id"], 
                        **arguments["updates"]
                    )
                    if profile:
                        return [TextContent(
                            type="text",
                            text=f"User profile updated successfully:\n{json.dumps(profile.dict(), indent=2, default=str)}"
                        )]
                    else:
                        return [TextContent(
                            type="text",
                            text=f"User profile not found for ID: {arguments['user_id']}"
                        )]
                
                elif name == "add_stock_holding":
                    success = self.user_agent.add_stock_holding(**arguments)
                    return [TextContent(
                        type="text",
                        text=f"Stock holding {'added successfully' if success else 'failed to add'}"
                    )]
                
                elif name == "remove_stock_holding":
                    success = self.user_agent.remove_stock_holding(**arguments)
                    return [TextContent(
                        type="text",
                        text=f"Stock holding {'removed successfully' if success else 'failed to remove'}"
                    )]
                
                elif name == "get_portfolio_summary":
                    summary = self.user_agent.get_portfolio_summary(arguments["user_id"])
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
                
                elif name == "list_all_users":
                    users = self.user_agent.list_all_users()
                    return [TextContent(
                        type="text",
                        text=f"All users: {json.dumps(users, indent=2)}"
                    )]
                
                elif name == "delete_user_profile":
                    success = self.user_agent.delete_user_profile(arguments["user_id"])
                    return [TextContent(
                        type="text",
                        text=f"User profile {'deleted successfully' if success else 'not found'}"
                    )]
                
                elif name == "get_user_context_from_other_agents":
                    context = self.user_agent.get_user_context_from_other_agents(arguments["user_id"])
                    return [TextContent(
                        type="text",
                        text=f"User context from other agents: {json.dumps(context, indent=2)}"
                    )]
                
                elif name == "request_sentiment_analysis":
                    request_id = self.user_agent.request_sentiment_analysis(arguments["user_id"])
                    return [TextContent(
                        type="text",
                        text=f"Sentiment analysis requested. Request ID: {request_id}"
                    )]
                
                elif name == "request_portfolio_analysis":
                    request_id = self.user_agent.request_portfolio_analysis(arguments["user_id"])
                    return [TextContent(
                        type="text",
                        text=f"Portfolio analysis requested. Request ID: {request_id}"
                    )]
                
                elif name == "search_memory_bank":
                    # Convert memory_type string to enum if provided
                    if "memory_type" in arguments and arguments["memory_type"]:
                        arguments["memory_type"] = MemoryType(arguments["memory_type"])
                    
                    memories = self.user_agent.memory_bank.search_memories(**arguments)
                    memory_data = []
                    for memory in memories:
                        memory_data.append({
                            "id": memory.id,
                            "title": memory.title,
                            "memory_type": memory.memory_type.value,
                            "agent_id": memory.agent_id,
                            "created_at": memory.created_at.isoformat(),
                            "tags": memory.tags,
                            "content_summary": str(memory.content)[:200] + "..." if len(str(memory.content)) > 200 else str(memory.content)
                        })
                    return [TextContent(
                        type="text",
                        text=f"Memory bank search results: {json.dumps(memory_data, indent=2)}"
                    )]
                
                elif name == "get_memory_bank_stats":
                    stats = self.user_agent.memory_bank.get_memory_stats()
                    return [TextContent(
                        type="text",
                        text=f"Memory bank statistics: {json.dumps(stats, indent=2)}"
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
    """Main entry point for the UserAgent MCP server."""
    server = UserAgentMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())

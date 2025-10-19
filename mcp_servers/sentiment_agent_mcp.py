"""
MCP Server for UserSentimentAgent - Provides sentiment analysis and tracking tools.
"""
import asyncio
import json
from typing import Any, Dict, List, Optional
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Import our existing UserSentimentAgent
import sys
sys.path.append(str(Path(__file__).parent.parent))
from agents.user_sentiment_agent import UserSentimentAgent


class SentimentAgentMCPServer:
    """MCP Server for UserSentimentAgent functionality."""
    
    def __init__(self):
        self.server = Server("sentiment-agent")
        self.sentiment_agent = UserSentimentAgent()
        self._setup_tools()
    
    def _setup_tools(self):
        """Setup MCP tools for sentiment analysis operations."""
        
        @self.server.list_tools()
        def list_tools() -> List[Tool]:
            """List available tools for sentiment analysis."""
            return [
                Tool(
                    name="capture_sentiment",
                    description="Capture user sentiment data with market outlook and confidence",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "market_sentiment": {
                                "type": "string",
                                "enum": ["bullish", "bearish", "neutral"],
                                "description": "Market sentiment outlook"
                            },
                            "confidence_level": {
                                "type": "number",
                                "description": "Confidence in market view (0-1)",
                                "minimum": 0,
                                "maximum": 1
                            },
                            "concerns": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of current investment concerns"
                            },
                            "goals_priority": {
                                "type": "object",
                                "description": "Dictionary of goal priorities with weights"
                            },
                            "risk_tolerance_change": {
                                "type": "number",
                                "description": "Change in risk tolerance (-1 to 1)",
                                "minimum": -1,
                                "maximum": 1
                            },
                            "notes": {
                                "type": "string",
                                "description": "Additional notes or thoughts"
                            }
                        },
                        "required": ["user_id", "market_sentiment", "confidence_level"]
                    }
                ),
                Tool(
                    name="capture_sentiment_from_text",
                    description="Capture sentiment from natural language text input",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "text_input": {
                                "type": "string",
                                "description": "Natural language text describing user's feelings/concerns"
                            },
                            "confidence_level": {
                                "type": "number",
                                "description": "Optional confidence level (if not provided, will be estimated)",
                                "minimum": 0,
                                "maximum": 1
                            }
                        },
                        "required": ["user_id", "text_input"]
                    }
                ),
                Tool(
                    name="get_sentiment_history",
                    description="Get sentiment history for a user",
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
                    name="get_latest_sentiment",
                    description="Get the most recent sentiment for a user",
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
                    name="get_sentiment_trend",
                    description="Analyze sentiment trend over time",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "days": {
                                "type": "integer",
                                "description": "Number of days to analyze",
                                "minimum": 1,
                                "default": 30
                            }
                        },
                        "required": ["user_id"]
                    }
                ),
                Tool(
                    name="generate_sentiment_insights",
                    description="Generate insights based on user's sentiment history",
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
                    name="analyze_sentiment_keywords",
                    description="Analyze sentiment from a list of keywords or phrases",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "keywords": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of keywords or phrases to analyze"
                            },
                            "context": {
                                "type": "string",
                                "description": "Context or additional information about the keywords"
                            }
                        },
                        "required": ["user_id", "keywords"]
                    }
                ),
                Tool(
                    name="get_sentiment_statistics",
                    description="Get statistical summary of sentiment data",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "period_days": {
                                "type": "integer",
                                "description": "Period to analyze in days",
                                "minimum": 1,
                                "default": 30
                            }
                        },
                        "required": ["user_id"]
                    }
                )
            ]
        
        @self.server.call_tool()
        def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls for sentiment analysis operations."""
            try:
                if name == "capture_sentiment":
                    sentiment = self.sentiment_agent.capture_sentiment(**arguments)
                    return [TextContent(
                        type="text",
                        text=f"Sentiment captured successfully:\n{json.dumps(sentiment.dict(), indent=2, default=str)}"
                    )]
                
                elif name == "capture_sentiment_from_text":
                    sentiment = self.sentiment_agent.capture_sentiment_from_text(**arguments)
                    return [TextContent(
                        type="text",
                        text=f"Sentiment captured from text:\n{json.dumps(sentiment.dict(), indent=2, default=str)}"
                    )]
                
                elif name == "get_sentiment_history":
                    history = self.sentiment_agent.get_sentiment_history(arguments["user_id"])
                    history_data = [sentiment.dict() for sentiment in history]
                    return [TextContent(
                        type="text",
                        text=f"Sentiment history:\n{json.dumps(history_data, indent=2, default=str)}"
                    )]
                
                elif name == "get_latest_sentiment":
                    latest = self.sentiment_agent.get_latest_sentiment(arguments["user_id"])
                    if latest:
                        return [TextContent(
                            type="text",
                            text=f"Latest sentiment:\n{json.dumps(latest.dict(), indent=2, default=str)}"
                        )]
                    else:
                        return [TextContent(
                            type="text",
                            text=f"No sentiment data found for user: {arguments['user_id']}"
                        )]
                
                elif name == "get_sentiment_trend":
                    trend = self.sentiment_agent.get_sentiment_trend(
                        arguments["user_id"], 
                        arguments.get("days", 30)
                    )
                    return [TextContent(
                        type="text",
                        text=f"Sentiment trend analysis:\n{json.dumps(trend, indent=2, default=str)}"
                    )]
                
                elif name == "generate_sentiment_insights":
                    insights = self.sentiment_agent.generate_sentiment_insights(arguments["user_id"])
                    return [TextContent(
                        type="text",
                        text=f"Sentiment insights:\n{json.dumps(insights, indent=2, default=str)}"
                    )]
                
                elif name == "analyze_sentiment_keywords":
                    # Create a text input from keywords and context
                    keywords_text = " ".join(arguments["keywords"])
                    context = arguments.get("context", "")
                    text_input = f"{context} {keywords_text}".strip()
                    
                    sentiment = self.sentiment_agent.capture_sentiment_from_text(
                        user_id=arguments["user_id"],
                        text_input=text_input
                    )
                    return [TextContent(
                        type="text",
                        text=f"Sentiment analysis from keywords:\n{json.dumps(sentiment.dict(), indent=2, default=str)}"
                    )]
                
                elif name == "get_sentiment_statistics":
                    # Get trend analysis as statistics
                    trend = self.sentiment_agent.get_sentiment_trend(
                        arguments["user_id"], 
                        arguments.get("period_days", 30)
                    )
                    
                    # Get latest sentiment for additional stats
                    latest = self.sentiment_agent.get_latest_sentiment(arguments["user_id"])
                    
                    statistics = {
                        "period_days": arguments.get("period_days", 30),
                        "trend_analysis": trend,
                        "latest_sentiment": latest.dict() if latest else None,
                        "summary": {
                            "total_entries": trend.get("total_entries", 0) if "error" not in trend else 0,
                            "dominant_sentiment": trend.get("dominant_sentiment", "unknown") if "error" not in trend else "unknown",
                            "average_confidence": trend.get("average_confidence", 0) if "error" not in trend else 0
                        }
                    }
                    
                    return [TextContent(
                        type="text",
                        text=f"Sentiment statistics:\n{json.dumps(statistics, indent=2, default=str)}"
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
    """Main entry point for the SentimentAgent MCP server."""
    server = SentimentAgentMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())

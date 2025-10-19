"""
MCP Server for LLM Agent - Provides natural language processing and AI analysis tools.
"""
import asyncio
import json
from typing import Any, Dict, List, Optional
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Import our existing LLM Agent
import sys
sys.path.append(str(Path(__file__).parent.parent))
from agents.llm_agent import LLMAgent, LLMProvider, ConversationType
from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator


class LLMAgentMCPServer:
    """MCP Server for LLM Agent functionality."""
    
    def __init__(self):
        self.server = Server("llm-agent")
        self.memory_bank = MemoryBank()
        self.coordinator = AgentCoordinator(self.memory_bank)
        self.llm_agent = LLMAgent(self.memory_bank, self.coordinator)
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Set up MCP server handlers."""
        
        @self.server.list_tools()
        def list_tools() -> List[Tool]:
            """List available tools for LLM operations."""
            return [
                Tool(
                    name="chat",
                    description="Chat with the LLM agent for natural language processing",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "message": {
                                "type": "string",
                                "description": "User message to send to the LLM"
                            },
                            "user_id": {
                                "type": "string",
                                "description": "User identifier (optional)"
                            },
                            "conversation_type": {
                                "type": "string",
                                "description": "Type of conversation",
                                "enum": ["portfolio_analysis", "investment_advice", "sentiment_analysis", "risk_assessment", "general_query", "system_interaction"],
                                "default": "general_query"
                            },
                            "provider": {
                                "type": "string",
                                "description": "LLM provider to use",
                                "enum": ["openai", "anthropic", "google", "local"],
                                "default": "openai"
                            },
                            "context": {
                                "type": "object",
                                "description": "Additional context for the conversation (optional)"
                            }
                        },
                        "required": ["message"]
                    }
                ),
                Tool(
                    name="analyze_sentiment",
                    description="Analyze sentiment of text using LLM",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "Text to analyze for sentiment"
                            },
                            "user_id": {
                                "type": "string",
                                "description": "User identifier (optional)"
                            }
                        },
                        "required": ["text"]
                    }
                ),
                Tool(
                    name="generate_investment_advice",
                    description="Generate personalized investment advice using LLM",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_profile": {
                                "type": "object",
                                "description": "User profile data"
                            },
                            "market_context": {
                                "type": "object",
                                "description": "Current market context and conditions"
                            },
                            "user_id": {
                                "type": "string",
                                "description": "User identifier (optional)"
                            }
                        },
                        "required": ["user_profile", "market_context"]
                    }
                ),
                Tool(
                    name="get_conversation_history",
                    description="Get conversation history for a user",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User identifier"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of conversations to return",
                                "default": 10
                            }
                        },
                        "required": ["user_id"]
                    }
                ),
                Tool(
                    name="update_llm_config",
                    description="Update LLM configuration",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "config": {
                                "type": "object",
                                "description": "LLM configuration updates"
                            }
                        },
                        "required": ["config"]
                    }
                ),
                Tool(
                    name="get_available_providers",
                    description="Get list of available LLM providers",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                Tool(
                    name="get_provider_config",
                    description="Get configuration for a specific provider",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "provider": {
                                "type": "string",
                                "description": "Provider name"
                            }
                        },
                        "required": ["provider"]
                    }
                ),
                Tool(
                    name="test_llm_connection",
                    description="Test connection to an LLM provider",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "provider": {
                                "type": "string",
                                "description": "Provider to test",
                                "enum": ["openai", "anthropic", "google", "local"]
                            }
                        },
                        "required": ["provider"]
                    }
                )
            ]
        
        @self.server.call_tool()
        def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls for LLM operations."""
            try:
                if name == "chat":
                    # Run async chat function
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        response = loop.run_until_complete(
                            self.llm_agent.chat(
                                message=arguments["message"],
                                user_id=arguments.get("user_id"),
                                conversation_type=ConversationType(arguments.get("conversation_type", "general_query")),
                                provider=LLMProvider(arguments.get("provider", "openai")),
                                context=arguments.get("context")
                            )
                        )
                        return [TextContent(
                            type="text",
                            text=f"LLM Response: {json.dumps(response.to_dict(), indent=2)}"
                        )]
                    finally:
                        loop.close()
                
                elif name == "analyze_sentiment":
                    response = self.llm_agent.analyze_sentiment(
                        text=arguments["text"],
                        user_id=arguments.get("user_id")
                    )
                    return [TextContent(
                        type="text",
                        text=f"Sentiment Analysis: {json.dumps(response.to_dict(), indent=2)}"
                    )]
                
                elif name == "generate_investment_advice":
                    response = self.llm_agent.generate_investment_advice(
                        user_profile=arguments["user_profile"],
                        market_context=arguments["market_context"],
                        user_id=arguments.get("user_id")
                    )
                    return [TextContent(
                        type="text",
                        text=f"Investment Advice: {json.dumps(response.to_dict(), indent=2)}"
                    )]
                
                elif name == "get_conversation_history":
                    history = self.llm_agent.get_conversation_history(arguments["user_id"])
                    limit = arguments.get("limit", 10)
                    limited_history = history[-limit:] if history else []
                    history_data = [r.to_dict() for r in limited_history]
                    return [TextContent(
                        type="text",
                        text=f"Conversation History: {json.dumps(history_data, indent=2)}"
                    )]
                
                elif name == "update_llm_config":
                    self.llm_agent.update_llm_config(arguments["config"])
                    return [TextContent(
                        type="text",
                        text="LLM configuration updated successfully"
                    )]
                
                elif name == "get_available_providers":
                    providers = self.llm_agent.get_available_providers()
                    return [TextContent(
                        type="text",
                        text=f"Available providers: {json.dumps(providers, indent=2)}"
                    )]
                
                elif name == "get_provider_config":
                    config = self.llm_agent.get_provider_config(arguments["provider"])
                    return [TextContent(
                        type="text",
                        text=f"Provider config: {json.dumps(config, indent=2)}"
                    )]
                
                elif name == "test_llm_connection":
                    provider = arguments["provider"]
                    try:
                        # Test with a simple message
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        try:
                            response = loop.run_until_complete(
                                self.llm_agent.chat(
                                    message="Hello, this is a test message.",
                                    conversation_type=ConversationType.GENERAL_QUERY,
                                    provider=LLMProvider(provider)
                                )
                            )
                            return [TextContent(
                                type="text",
                                text=f"Connection test successful for {provider}: {response.content[:100]}..."
                            )]
                        finally:
                            loop.close()
                    except Exception as e:
                        return [TextContent(
                            type="text",
                            text=f"Connection test failed for {provider}: {str(e)}"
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
    """Main entry point."""
    server = LLMAgentMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())

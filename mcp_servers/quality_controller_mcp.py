"""
MCP Server for Research Quality Controller - Provides quality assessment tools.
"""
import asyncio
import json
from typing import Any, Dict, List, Optional
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Import our existing Quality Controller
import sys
sys.path.append(str(Path(__file__).parent.parent))
from agents.research_quality_controller import ResearchQualityController, QualityLevel, QualityMetric
from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator


class QualityControllerMCPServer:
    """MCP Server for Research Quality Controller functionality."""
    
    def __init__(self):
        self.server = Server("quality-controller")
        self.memory_bank = MemoryBank()
        self.coordinator = AgentCoordinator(self.memory_bank)
        self.quality_controller = ResearchQualityController(self.memory_bank, self.coordinator)
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Set up MCP server handlers."""
        
        @self.server.list_tools()
        def list_tools() -> List[Tool]:
            """List available tools for quality control."""
            return [
                Tool(
                    name="assess_output_quality",
                    description="Assess the quality of an agent's output",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "agent_id": {
                                "type": "string",
                                "description": "ID of the agent that produced the output"
                            },
                            "output_id": {
                                "type": "string",
                                "description": "Unique identifier for the output"
                            },
                            "output_type": {
                                "type": "string",
                                "description": "Type of output (analysis, recommendation, etc.)"
                            },
                            "output_content": {
                                "type": "object",
                                "description": "The actual output content to assess"
                            },
                            "user_id": {
                                "type": "string",
                                "description": "Associated user ID (optional)"
                            },
                            "context": {
                                "type": "object",
                                "description": "Additional context for assessment (optional)"
                            }
                        },
                        "required": ["agent_id", "output_id", "output_type", "output_content"]
                    }
                ),
                Tool(
                    name="get_quality_history",
                    description="Get quality assessment history for a user or agent",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User ID to get history for (optional)"
                            },
                            "agent_id": {
                                "type": "string",
                                "description": "Agent ID to get history for (optional)"
                            }
                        },
                        "required": []
                    }
                ),
                Tool(
                    name="get_agent_performance_report",
                    description="Get performance report for a specific agent",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "agent_id": {
                                "type": "string",
                                "description": "Agent ID to get performance report for"
                            }
                        },
                        "required": ["agent_id"]
                    }
                ),
                Tool(
                    name="optimize_agent_output",
                    description="Optimize agent output based on quality assessment",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "agent_id": {
                                "type": "string",
                                "description": "ID of the agent"
                            },
                            "output_content": {
                                "type": "object",
                                "description": "Original output content"
                            },
                            "assessment_id": {
                                "type": "string",
                                "description": "ID of the quality assessment to use for optimization"
                            }
                        },
                        "required": ["agent_id", "output_content", "assessment_id"]
                    }
                ),
                Tool(
                    name="set_quality_thresholds",
                    description="Update quality thresholds for assessment",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "thresholds": {
                                "type": "object",
                                "description": "Dictionary of quality metric thresholds",
                                "additionalProperties": {
                                    "type": "number",
                                    "minimum": 0,
                                    "maximum": 1
                                }
                            }
                        },
                        "required": ["thresholds"]
                    }
                ),
                Tool(
                    name="get_quality_thresholds",
                    description="Get current quality thresholds",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                Tool(
                    name="get_quality_summary",
                    description="Get quality summary for a user",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User ID to get quality summary for"
                            }
                        },
                        "required": ["user_id"]
                    }
                ),
                Tool(
                    name="search_quality_assessments",
                    description="Search quality assessments in the memory bank",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "User ID to search for"
                            },
                            "agent_id": {
                                "type": "string",
                                "description": "Agent ID to search for"
                            },
                            "quality_level": {
                                "type": "string",
                                "description": "Quality level to filter by",
                                "enum": ["excellent", "good", "acceptable", "poor", "critical"]
                            },
                            "output_type": {
                                "type": "string",
                                "description": "Output type to filter by"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of results",
                                "default": 10
                            }
                        },
                        "required": []
                    }
                )
            ]
        
        @self.server.call_tool()
        def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls for quality controller operations."""
            try:
                if name == "assess_output_quality":
                    assessment = self.quality_controller.assess_output_quality(
                        agent_id=arguments["agent_id"],
                        output_id=arguments["output_id"],
                        output_type=arguments["output_type"],
                        output_content=arguments["output_content"],
                        user_id=arguments.get("user_id"),
                        context=arguments.get("context")
                    )
                    return [TextContent(
                        type="text",
                        text=f"Quality assessment completed: {json.dumps(assessment.to_dict(), indent=2)}"
                    )]
                
                elif name == "get_quality_history":
                    assessments = self.quality_controller.get_quality_history(
                        user_id=arguments.get("user_id"),
                        agent_id=arguments.get("agent_id")
                    )
                    assessment_data = [a.to_dict() for a in assessments]
                    return [TextContent(
                        type="text",
                        text=f"Quality history: {json.dumps(assessment_data, indent=2)}"
                    )]
                
                elif name == "get_agent_performance_report":
                    report = self.quality_controller.get_agent_performance_report(
                        agent_id=arguments["agent_id"]
                    )
                    return [TextContent(
                        type="text",
                        text=f"Agent performance report: {json.dumps(report, indent=2)}"
                    )]
                
                elif name == "optimize_agent_output":
                    # Get the assessment first
                    assessments = self.quality_controller.get_quality_history()
                    assessment = None
                    for a in assessments:
                        if a.output_id == arguments["assessment_id"]:
                            assessment = a
                            break
                    
                    if not assessment:
                        return [TextContent(
                            type="text",
                            text=f"Assessment not found: {arguments['assessment_id']}"
                        )]
                    
                    optimized_output = self.quality_controller.optimize_agent_output(
                        agent_id=arguments["agent_id"],
                        output_content=arguments["output_content"],
                        assessment=assessment
                    )
                    return [TextContent(
                        type="text",
                        text=f"Optimized output: {json.dumps(optimized_output, indent=2)}"
                    )]
                
                elif name == "set_quality_thresholds":
                    # Convert string keys to QualityMetric enum
                    thresholds = {}
                    for key, value in arguments["thresholds"].items():
                        try:
                            metric = QualityMetric(key)
                            thresholds[metric] = value
                        except ValueError:
                            return [TextContent(
                                type="text",
                                text=f"Invalid quality metric: {key}"
                            )]
                    
                    self.quality_controller.set_quality_thresholds(thresholds)
                    return [TextContent(
                        type="text",
                        text="Quality thresholds updated successfully"
                    )]
                
                elif name == "get_quality_thresholds":
                    thresholds = self.quality_controller.get_quality_thresholds()
                    threshold_data = {k.value: v for k, v in thresholds.items()}
                    return [TextContent(
                        type="text",
                        text=f"Current quality thresholds: {json.dumps(threshold_data, indent=2)}"
                    )]
                
                elif name == "get_quality_summary":
                    assessments = self.quality_controller.get_quality_history(
                        user_id=arguments["user_id"]
                    )
                    summary = self.quality_controller._generate_quality_summary(assessments)
                    return [TextContent(
                        type="text",
                        text=f"Quality summary: {json.dumps(summary, indent=2)}"
                    )]
                
                elif name == "search_quality_assessments":
                    # Search in memory bank for quality assessments
                    memories = self.memory_bank.search_memories(
                        user_id=arguments.get("user_id"),
                        agent_id=arguments.get("agent_id"),
                        tags=["quality_assessment"],
                        limit=arguments.get("limit", 10)
                    )
                    
                    # Filter by quality level and output type if specified
                    filtered_memories = []
                    for memory in memories:
                        if arguments.get("quality_level"):
                            if memory.tags and arguments["quality_level"] not in memory.tags:
                                continue
                        if arguments.get("output_type"):
                            if memory.content.get("output_type") != arguments["output_type"]:
                                continue
                        filtered_memories.append(memory)
                    
                    memory_data = []
                    for memory in filtered_memories:
                        memory_data.append({
                            "id": memory.id,
                            "title": memory.title,
                            "agent_id": memory.agent_id,
                            "created_at": memory.created_at.isoformat(),
                            "tags": memory.tags,
                            "content_summary": str(memory.content)[:200] + "..." if len(str(memory.content)) > 200 else str(memory.content)
                        })
                    
                    return [TextContent(
                        type="text",
                        text=f"Quality assessments found: {json.dumps(memory_data, indent=2)}"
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
    server = QualityControllerMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())

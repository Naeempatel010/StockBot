"""
Test script for MCP servers in the Stock Agent system.
"""
import asyncio
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, Any

# Add the project root to the path
sys.path.append(str(Path(__file__).parent))

from mcp_servers.user_agent_mcp import UserAgentMCPServer
from mcp_servers.sentiment_agent_mcp import SentimentAgentMCPServer
from mcp_servers.master_agent_mcp import MasterAgentMCPServer


class MCPServerTester:
    """Test class for MCP servers."""
    
    def __init__(self):
        self.servers = {
            "user-agent": UserAgentMCPServer(),
            "sentiment-agent": SentimentAgentMCPServer(),
            "master-agent": MasterAgentMCPServer()
        }
    
    async def test_server_tools(self, server_name: str) -> Dict[str, Any]:
        """Test tools for a specific server."""
        print(f"\nTesting {server_name} server...")
        print("=" * 50)
        
        server = self.servers[server_name]
        results = {"server": server_name, "tools_tested": 0, "tools_passed": 0, "errors": []}
        
        try:
            # Get available tools
            tools = server.server.list_tools()
            print(f"Available tools: {len(tools)}")
            
            for tool in tools:
                results["tools_tested"] += 1
                print(f"\nTesting tool: {tool.name}")
                print(f"Description: {tool.description}")
                
                # Test with sample data based on tool name
                test_args = self._get_test_arguments(tool.name, server_name)
                
                if test_args:
                    try:
                        # Call the tool
                        response = server.server.call_tool(tool.name, test_args)
                        print(f"[green]Tool {tool.name} executed successfully[/green]")
                        print(f"Response: {response[0].text[:200]}...")
                        results["tools_passed"] += 1
                    except Exception as e:
                        print(f"[red]Tool {tool.name} failed: {str(e)}[/red]")
                        results["errors"].append(f"{tool.name}: {str(e)}")
                else:
                    print(f"- Tool {tool.name} skipped (no test data)")
        
        except Exception as e:
            print(f"Error testing server {server_name}: {str(e)}")
            results["errors"].append(f"Server error: {str(e)}")
        
        return results
    
    def _get_test_arguments(self, tool_name: str, server_name: str) -> Dict[str, Any]:
        """Get test arguments for a specific tool."""
        base_user_id = "test_mcp_user_001"
        
        if server_name == "user-agent":
            if tool_name == "create_user_profile":
                return {
                    "user_id": base_user_id,
                    "name": "MCP Test User",
                    "age": 30,
                    "income": 60000,
                    "risk_level": "moderate",
                    "experience_level": "intermediate",
                    "investment_goals": ["retirement", "wealth_building"],
                    "time_horizon_years": 15,
                    "portfolio_value": 20000,
                    "monthly_investment": 800
                }
            elif tool_name == "get_user_profile":
                return {"user_id": base_user_id}
            elif tool_name == "add_stock_holding":
                return {
                    "user_id": base_user_id,
                    "symbol": "TEST",
                    "shares": 100,
                    "purchase_price": 50.0,
                    "current_price": 55.0,
                    "sector": "Technology"
                }
            elif tool_name == "get_portfolio_summary":
                return {"user_id": base_user_id}
            elif tool_name == "list_all_users":
                return {}
        
        elif server_name == "sentiment-agent":
            if tool_name == "capture_sentiment":
                return {
                    "user_id": base_user_id,
                    "market_sentiment": "bullish",
                    "confidence_level": 0.7,
                    "concerns": ["inflation", "market_volatility"],
                    "notes": "Feeling optimistic about the market"
                }
            elif tool_name == "capture_sentiment_from_text":
                return {
                    "user_id": base_user_id,
                    "text_input": "I'm feeling very optimistic about the tech sector. The recent earnings reports look strong and I believe we're in a bull market."
                }
            elif tool_name == "get_sentiment_history":
                return {"user_id": base_user_id}
            elif tool_name == "get_latest_sentiment":
                return {"user_id": base_user_id}
            elif tool_name == "get_sentiment_trend":
                return {"user_id": base_user_id, "days": 30}
            elif tool_name == "generate_sentiment_insights":
                return {"user_id": base_user_id}
        
        elif server_name == "master-agent":
            if tool_name == "create_user_profile":
                return {
                    "user_id": f"{base_user_id}_master",
                    "name": "Master Test User",
                    "age": 35,
                    "income": 80000,
                    "risk_level": "aggressive",
                    "experience_level": "advanced",
                    "investment_goals": ["wealth_building", "speculation"],
                    "time_horizon_years": 20,
                    "portfolio_value": 50000,
                    "monthly_investment": 1500
                }
            elif tool_name == "generate_portfolio_analysis":
                return {"user_id": f"{base_user_id}_master"}
            elif tool_name == "get_portfolio_summary":
                return {"user_id": f"{base_user_id}_master"}
            elif tool_name == "get_system_status":
                return {}
            elif tool_name == "list_all_users":
                return {}
            elif tool_name == "generate_comprehensive_report":
                return {
                    "user_id": f"{base_user_id}_master",
                    "include_sentiment": True,
                    "include_recommendations": True
                }
        
        return {}
    
    async def run_all_tests(self) -> Dict[str, Any]:
        """Run tests for all servers."""
        print("Starting MCP Server Tests")
        print("=" * 60)
        
        all_results = {
            "total_servers": len(self.servers),
            "servers_tested": 0,
            "servers_passed": 0,
            "total_tools_tested": 0,
            "total_tools_passed": 0,
            "server_results": {}
        }
        
        for server_name in self.servers:
            try:
                results = await self.test_server_tools(server_name)
                all_results["server_results"][server_name] = results
                all_results["servers_tested"] += 1
                all_results["total_tools_tested"] += results["tools_tested"]
                all_results["total_tools_passed"] += results["tools_passed"]
                
                if results["tools_passed"] == results["tools_tested"] and not results["errors"]:
                    all_results["servers_passed"] += 1
                
            except Exception as e:
                print(f"Failed to test server {server_name}: {str(e)}")
                all_results["server_results"][server_name] = {
                    "server": server_name,
                    "tools_tested": 0,
                    "tools_passed": 0,
                    "errors": [f"Server startup failed: {str(e)}"]
                }
        
        return all_results
    
    def print_summary(self, results: Dict[str, Any]):
        """Print test summary."""
        print("\n" + "=" * 60)
        print("MCP SERVER TEST SUMMARY")
        print("=" * 60)
        
        print(f"Total Servers: {results['total_servers']}")
        print(f"Servers Tested: {results['servers_tested']}")
        print(f"Servers Passed: {results['servers_passed']}")
        print(f"Total Tools Tested: {results['total_tools_tested']}")
        print(f"Total Tools Passed: {results['total_tools_passed']}")
        
        if results['total_tools_tested'] > 0:
            success_rate = (results['total_tools_passed'] / results['total_tools_tested']) * 100
            print(f"Success Rate: {success_rate:.1f}%")
        
        print("\nServer Details:")
        for server_name, server_results in results['server_results'].items():
            print(f"\n{server_name}:")
            print(f"  Tools Tested: {server_results['tools_tested']}")
            print(f"  Tools Passed: {server_results['tools_passed']}")
            if server_results['errors']:
                print(f"  Errors: {len(server_results['errors'])}")
                for error in server_results['errors']:
                    print(f"    - {error}")
        
        # Overall result
        if results['servers_passed'] == results['total_servers']:
            print("\n[green]All MCP servers passed tests![/green]")
        else:
            print(f"\n[yellow]{results['total_servers'] - results['servers_passed']} servers had issues[/yellow]")


async def main():
    """Main test function."""
    tester = MCPServerTester()
    results = await tester.run_all_tests()
    tester.print_summary(results)
    
    # Exit with appropriate code
    if results['servers_passed'] == results['total_servers']:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

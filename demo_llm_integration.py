"""
Demo script showing LLM integration with Stock Agent system.
"""
import asyncio
import json
from pathlib import Path

# Add parent directory to path for imports
import sys
sys.path.append(str(Path(__file__).parent))

from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator
from agents.llm_agent import LLMAgent, LLMProvider, ConversationType
from agents.user_agent import UserAgent
from agents.user_sentiment_agent import UserSentimentAgent
from master_agent import MasterAgent


async def demo_basic_llm_chat():
    """Demo basic LLM chat functionality."""
    print("=== Demo: Basic LLM Chat ===")
    
    # Create LLM agent
    llm_agent = LLMAgent()
    
    # Test different conversation types
    conversation_examples = [
        {
            "message": "What are the benefits of index funds for retirement planning?",
            "type": ConversationType.INVESTMENT_ADVICE,
            "description": "Investment Advice"
        },
        {
            "message": "I'm feeling anxious about market volatility. How should I handle this?",
            "type": ConversationType.SENTIMENT_ANALYSIS,
            "description": "Sentiment Analysis"
        },
        {
            "message": "Explain the risks in my current portfolio allocation",
            "type": ConversationType.RISK_ASSESSMENT,
            "description": "Risk Assessment"
        },
        {
            "message": "What is dollar-cost averaging and how does it work?",
            "type": ConversationType.GENERAL_QUERY,
            "description": "General Query"
        }
    ]
    
    for example in conversation_examples:
        print(f"\n--- {example['description']} ---")
        print(f"User: {example['message']}")
        
        try:
            # Note: This would normally call the actual LLM API
            # For demo purposes, we're showing the structure
            response = await llm_agent.chat(
                message=example['message'],
                conversation_type=example['type'],
                provider=LLMProvider.OPENAI,
                user_id="demo_user"
            )
            
            print(f"LLM Response: {response.content}")
            print(f"Provider: {response.provider.value}")
            print(f"Model: {response.model}")
            print(f"Confidence: {response.confidence}")
            
        except Exception as e:
            print(f"Note: LLM API not configured - {str(e)}")
            print("This is expected in demo mode without API keys")
    
    print("\n" + "="*50)


def demo_llm_with_existing_agents():
    """Demo LLM integration with existing agents."""
    print("=== Demo: LLM Integration with Existing Agents ===")
    
    # Create integrated system
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    
    # Create all agents
    user_agent = UserAgent(memory_bank=memory_bank, coordinator=coordinator)
    sentiment_agent = UserSentimentAgent(memory_bank=memory_bank, coordinator=coordinator)
    master_agent = MasterAgent(memory_bank=memory_bank, coordinator=coordinator)
    llm_agent = LLMAgent(memory_bank=memory_bank, coordinator=coordinator)
    
    # Create a demo user
    user_id = "demo_user_001"
    print(f"\nCreating user profile for {user_id}...")
    
    try:
        profile = user_agent.create_user_profile(
            user_id=user_id,
            name="Demo User",
            age=30,
            income=75000.0,
            risk_level="moderate",
            experience_level="intermediate",
            investment_goals=["retirement", "wealth_building"],
            time_horizon_years=25,
            portfolio_value=50000.0,
            monthly_investment=1000.0
        )
        print(f"Created profile: {profile.name}")
        
        # Add some stock holdings
        user_agent.add_stock_holding(user_id, "AAPL", 10, 150.0)
        user_agent.add_stock_holding(user_id, "GOOGL", 5, 2500.0)
        user_agent.add_stock_holding(user_id, "MSFT", 8, 300.0)
        print("Added stock holdings: AAPL, GOOGL, MSFT")
        
        # Capture sentiment
        sentiment = sentiment_agent.capture_sentiment(
            user_id=user_id,
            market_sentiment="bullish",
            confidence_level=0.8,
            concerns=["market_volatility"],
            risk_tolerance_change=0.1
        )
        print(f"Captured sentiment: {sentiment.market_sentiment}")
        
        # Generate portfolio analysis
        analysis = master_agent.generate_basic_portfolio_analysis(user_id)
        print(f"Generated portfolio analysis: {analysis.get('analysis_type', 'unknown')}")
        
        # Now demonstrate LLM integration
        print("\n--- LLM Integration Demo ---")
        
        # Get user context for LLM
        user_context = memory_bank.search_memories(user_id=user_id, limit=5)
        print(f"Found {len(user_context)} memories for user context")
        
        # Simulate LLM analysis (without actual API call)
        print("\nSimulating LLM analysis of user portfolio...")
        print("LLM would analyze:")
        print("- User profile and risk tolerance")
        print("- Current portfolio composition")
        print("- Market sentiment and concerns")
        print("- Portfolio analysis results")
        print("- Generate personalized recommendations")
        
        # Show conversation history
        history = llm_agent.get_conversation_history(user_id)
        print(f"\nLLM conversation history: {len(history)} entries")
        
        # Show memory bank integration
        llm_memories = memory_bank.search_memories(
            user_id=user_id,
            tags=["llm_conversation"],
            limit=10
        )
        print(f"LLM memories in memory bank: {len(llm_memories)}")
        
    except Exception as e:
        print(f"Demo error: {e}")
    
    print("\n" + "="*50)


def demo_llm_configuration():
    """Demo LLM configuration management."""
    print("=== Demo: LLM Configuration ===")
    
    llm_agent = LLMAgent()
    
    # Show current configuration
    print("Current LLM Configuration:")
    print(f"Default provider: {llm_agent.llm_config['default_provider']}")
    print(f"Available providers: {llm_agent.get_available_providers()}")
    
    # Show provider configurations
    for provider in llm_agent.get_available_providers():
        config = llm_agent.get_provider_config(provider)
        print(f"\n{provider.upper()} Configuration:")
        print(f"  Model: {config.get('model', 'N/A')}")
        print(f"  Max tokens: {config.get('max_tokens', 'N/A')}")
        print(f"  Temperature: {config.get('temperature', 'N/A')}")
        print(f"  API Key configured: {'Yes' if config.get('api_key') else 'No'}")
    
    # Show system prompts
    print("\nSystem Prompts:")
    for prompt_type, prompt in llm_agent.llm_config['system_prompts'].items():
        print(f"  {prompt_type}: {prompt[:100]}...")
    
    print("\n" + "="*50)


def demo_llm_tools():
    """Demo LLM MCP tools."""
    print("=== Demo: LLM MCP Tools ===")
    
    print("Available LLM MCP Tools:")
    tools = [
        "chat - Chat with the LLM agent",
        "analyze_sentiment - Analyze text sentiment",
        "generate_investment_advice - Generate investment advice",
        "get_conversation_history - Get chat history",
        "update_llm_config - Update LLM configuration",
        "get_available_providers - List available providers",
        "get_provider_config - Get provider configuration",
        "test_llm_connection - Test provider connection"
    ]
    
    for tool in tools:
        print(f"  - {tool}")
    
    print("\nExample MCP Usage:")
    print("  python mcp_servers/llm_agent_mcp.py chat --message 'Hello' --provider openai")
    print("  python mcp_servers/llm_agent_mcp.py test_llm_connection --provider openai")
    print("  python mcp_servers/llm_agent_mcp.py get_available_providers")
    
    print("\n" + "="*50)


async def main():
    """Main demo function."""
    print("LLM Integration Demo for Stock Agent System")
    print("=" * 60)
    
    # Run demos
    await demo_basic_llm_chat()
    demo_llm_with_existing_agents()
    demo_llm_configuration()
    demo_llm_tools()
    
    print("\nDemo completed!")
    print("\nNext Steps:")
    print("1. Set up API keys for your preferred LLM provider")
    print("2. Configure llm_config.json with your settings")
    print("3. Test LLM connections using the MCP tools")
    print("4. Start using LLM-powered features in your Stock Agent system")
    print("\nFor detailed setup instructions, see docs/LLM_INTEGRATION_GUIDE.md")


if __name__ == "__main__":
    asyncio.run(main())

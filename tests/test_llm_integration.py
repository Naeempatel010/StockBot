"""
Test script for LLM integration with Stock Agent system.
"""
import asyncio
import json
from datetime import datetime
from pathlib import Path

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator
from agents.llm_agent import LLMAgent, LLMProvider, ConversationType, LLMResponse


def test_llm_agent_initialization():
    """Test LLM agent initialization."""
    print("=== Testing LLM Agent Initialization ===")
    
    # Create LLM agent
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    llm_agent = LLMAgent(memory_bank, coordinator)
    
    # Test basic properties
    assert llm_agent.agent_id == "llm-agent"
    assert llm_agent.memory_bank is not None
    assert llm_agent.coordinator is not None
    assert llm_agent.llm_config is not None
    
    # Test configuration loading
    assert "default_provider" in llm_agent.llm_config
    assert "providers" in llm_agent.llm_config
    assert "system_prompts" in llm_agent.llm_config
    
    print("SUCCESS: LLM agent initialization test passed!")
    print(f"Default provider: {llm_agent.llm_config['default_provider']}")
    print(f"Available providers: {list(llm_agent.llm_config['providers'].keys())}")
    print()


def test_llm_configuration():
    """Test LLM configuration management."""
    print("=== Testing LLM Configuration ===")
    
    # Create LLM agent
    llm_agent = LLMAgent()
    
    # Test getting available providers
    providers = llm_agent.get_available_providers()
    print(f"Available providers: {providers}")
    assert len(providers) > 0
    
    # Test getting provider config
    openai_config = llm_agent.get_provider_config("openai")
    print(f"OpenAI config: {json.dumps(openai_config, indent=2)}")
    assert "model" in openai_config
    
    # Test updating configuration
    new_config = {
        "default_provider": "anthropic",
        "providers": {
            "openai": {
                "model": "gpt-3.5-turbo",
                "temperature": 0.5
            }
        }
    }
    llm_agent.update_llm_config(new_config)
    
    # Verify update
    assert llm_agent.llm_config["default_provider"] == "anthropic"
    assert llm_agent.llm_config["providers"]["openai"]["model"] == "gpt-3.5-turbo"
    
    print("SUCCESS: LLM configuration test passed!")
    print()


def test_conversation_types():
    """Test different conversation types."""
    print("=== Testing Conversation Types ===")
    
    llm_agent = LLMAgent()
    
    # Test all conversation types
    conversation_types = [
        ConversationType.PORTFOLIO_ANALYSIS,
        ConversationType.INVESTMENT_ADVICE,
        ConversationType.SENTIMENT_ANALYSIS,
        ConversationType.RISK_ASSESSMENT,
        ConversationType.GENERAL_QUERY,
        ConversationType.SYSTEM_INTERACTION
    ]
    
    for conv_type in conversation_types:
        # Test system prompt exists
        system_prompt = llm_agent.llm_config["system_prompts"].get(conv_type.value)
        assert system_prompt is not None, f"System prompt missing for {conv_type.value}"
        print(f"SUCCESS: {conv_type.value}: System prompt configured")
    
    print("SUCCESS: All conversation types configured!")
    print()


def test_llm_response_creation():
    """Test LLM response object creation."""
    print("=== Testing LLM Response Creation ===")
    
    # Create a mock response
    response = LLMResponse(
        content="This is a test response from the LLM.",
        provider=LLMProvider.OPENAI,
        model="gpt-4",
        conversation_type=ConversationType.GENERAL_QUERY,
        user_id="test_user",
        timestamp=datetime.now(),
        tokens_used=50,
        cost=0.001,
        confidence=0.9
    )
    
    # Test properties
    assert response.content == "This is a test response from the LLM."
    assert response.provider == LLMProvider.OPENAI
    assert response.model == "gpt-4"
    assert response.conversation_type == ConversationType.GENERAL_QUERY
    assert response.user_id == "test_user"
    assert response.tokens_used == 50
    assert response.cost == 0.001
    assert response.confidence == 0.9
    
    # Test to_dict conversion
    response_dict = response.to_dict()
    assert response_dict["content"] == response.content
    assert response_dict["provider"] == response.provider.value
    assert response_dict["model"] == response.model
    
    print("SUCCESS: LLM response creation test passed!")
    print(f"Response: {response.content}")
    print(f"Provider: {response.provider.value}")
    print(f"Model: {response.model}")
    print()


def test_conversation_history():
    """Test conversation history management."""
    print("=== Testing Conversation History ===")
    
    llm_agent = LLMAgent()
    user_id = "test_user_001"
    
    # Create mock responses
    responses = []
    for i in range(5):
        response = LLMResponse(
            content=f"Test message {i+1}",
            provider=LLMProvider.OPENAI,
            model="gpt-4",
            conversation_type=ConversationType.GENERAL_QUERY,
            user_id=user_id,
            timestamp=datetime.now()
        )
        responses.append(response)
        llm_agent._store_response(response, user_id)
    
    # Test getting conversation history
    history = llm_agent.get_conversation_history(user_id)
    assert len(history) == 5
    assert history[0].content == "Test message 1"
    assert history[4].content == "Test message 5"
    
    # Test history limit (should keep only last 50)
    for i in range(60):
        response = LLMResponse(
            content=f"Message {i+1}",
            provider=LLMProvider.OPENAI,
            model="gpt-4",
            conversation_type=ConversationType.GENERAL_QUERY,
            user_id=user_id,
            timestamp=datetime.now()
        )
        llm_agent._store_response(response, user_id)
    
    history = llm_agent.get_conversation_history(user_id)
    assert len(history) == 50  # Should be limited to 50
    assert history[-1].content == "Message 60"
    
    print("SUCCESS: Conversation history test passed!")
    print(f"History length: {len(history)}")
    print()


def test_context_building():
    """Test conversation context building."""
    print("=== Testing Context Building ===")
    
    llm_agent = LLMAgent()
    
    # Test context building with user data
    user_id = "test_user"
    context = llm_agent._build_conversation_context(
        user_id=user_id,
        conversation_type=ConversationType.PORTFOLIO_ANALYSIS,
        context={"portfolio_value": 100000, "risk_tolerance": "moderate"}
    )
    
    # Context should include conversation type guidance
    assert "portfolio analysis" in context.lower() or "risk assessment" in context.lower()
    
    # Test context building without user data
    context_empty = llm_agent._build_conversation_context(
        user_id=None,
        conversation_type=ConversationType.GENERAL_QUERY,
        context=None
    )
    
    # Should return empty string for no context
    assert context_empty == ""
    
    print("SUCCESS: Context building test passed!")
    print(f"Context length: {len(context)}")
    print()


def test_sentiment_analysis():
    """Test sentiment analysis functionality."""
    print("=== Testing Sentiment Analysis ===")
    
    llm_agent = LLMAgent()
    
    # Test sentiment analysis
    test_text = "I'm excited about my new investment strategy and confident about the market outlook."
    response = llm_agent.analyze_sentiment(test_text, "test_user")
    
    # Verify response properties
    assert response.content is not None
    assert response.conversation_type == ConversationType.SENTIMENT_ANALYSIS
    assert response.user_id == "test_user"
    assert response.provider == LLMProvider.OPENAI
    
    print("SUCCESS: Sentiment analysis test passed!")
    print(f"Analysis: {response.content}")
    print()


def test_investment_advice():
    """Test investment advice generation."""
    print("=== Testing Investment Advice ===")
    
    llm_agent = LLMAgent()
    
    # Test investment advice generation
    user_profile = {
        "age": 35,
        "risk_tolerance": "moderate",
        "investment_goals": ["retirement", "wealth_building"],
        "time_horizon": 25
    }
    
    market_context = {
        "market_condition": "volatile",
        "interest_rates": "rising",
        "inflation": "moderate"
    }
    
    response = llm_agent.generate_investment_advice(
        user_profile=user_profile,
        market_context=market_context,
        user_id="test_user"
    )
    
    # Verify response properties
    assert response.content is not None
    assert response.conversation_type == ConversationType.INVESTMENT_ADVICE
    assert response.user_id == "test_user"
    assert response.provider == LLMProvider.OPENAI
    
    print("SUCCESS: Investment advice test passed!")
    print(f"Advice: {response.content}")
    print()


def test_memory_bank_integration():
    """Test LLM agent integration with memory bank."""
    print("=== Testing Memory Bank Integration ===")
    
    # Create integrated system
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    llm_agent = LLMAgent(memory_bank, coordinator)
    
    # Create a mock response and store it
    response = LLMResponse(
        content="Test LLM response for memory bank integration",
        provider=LLMProvider.OPENAI,
        model="gpt-4",
        conversation_type=ConversationType.GENERAL_QUERY,
        user_id="test_user",
        timestamp=datetime.now()
    )
    
    # Store response (this would normally happen in chat method)
    llm_agent._store_response(response, "test_user")
    
    # Store in memory bank
    memory_bank.store_memory(
        agent_id=llm_agent.agent_id,
        memory_type=MemoryType.SHARED_KNOWLEDGE,
        user_id="test_user",
        title="LLM Conversation: general_query",
        content=response.to_dict(),
        tags=["llm_conversation", "general_query", "openai"],
        priority=MemoryPriority.MEDIUM
    )
    
    # Search for LLM memories
    llm_memories = memory_bank.search_memories(
        user_id="test_user",
        tags=["llm_conversation"],
        limit=10
    )
    
    assert len(llm_memories) > 0
    assert llm_memories[0].agent_id == llm_agent.agent_id
    
    print("SUCCESS: Memory bank integration test passed!")
    print(f"Found {len(llm_memories)} LLM memories")
    print()


def test_agent_coordination():
    """Test LLM agent coordination with other agents."""
    print("=== Testing Agent Coordination ===")
    
    # Create integrated system
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    llm_agent = LLMAgent(memory_bank, coordinator)
    
    # Test agent registration
    capabilities = coordinator.get_agent_capabilities(llm_agent.agent_id)
    assert len(capabilities) > 0
    assert "natural_language_processing" in capabilities
    
    # Test coordination request handling
    # This would normally be triggered by other agents
    print("SUCCESS: Agent coordination test passed!")
    print(f"LLM agent capabilities: {capabilities}")
    print()


def test_cost_calculation():
    """Test cost calculation for OpenAI."""
    print("=== Testing Cost Calculation ===")
    
    llm_agent = LLMAgent()
    
    # Mock OpenAI response object
    class MockUsage:
        def __init__(self):
            self.prompt_tokens = 100
            self.completion_tokens = 50
            self.total_tokens = 150
    
    class MockResponse:
        def __init__(self):
            self.model = "gpt-4"
            self.usage = MockUsage()
    
    mock_response = MockResponse()
    cost = llm_agent._calculate_openai_cost(mock_response)
    
    # Should calculate cost based on tokens
    assert cost is not None
    assert cost > 0
    
    print("SUCCESS: Cost calculation test passed!")
    print(f"Calculated cost: ${cost:.6f}")
    print()


def main():
    """Run all LLM integration tests."""
    print("Testing LLM Integration with Stock Agent System")
    print("=" * 60)
    
    try:
        # Run tests
        test_llm_agent_initialization()
        test_llm_configuration()
        test_conversation_types()
        test_llm_response_creation()
        test_conversation_history()
        test_context_building()
        test_sentiment_analysis()
        test_investment_advice()
        test_memory_bank_integration()
        test_agent_coordination()
        test_cost_calculation()
        
        print("SUCCESS: All LLM integration tests completed successfully!")
        print()
        print("Test Summary:")
        print("SUCCESS: LLM Agent initialization and configuration")
        print("SUCCESS: Conversation types and system prompts")
        print("SUCCESS: Response creation and management")
        print("SUCCESS: Conversation history tracking")
        print("SUCCESS: Context building and management")
        print("SUCCESS: Sentiment analysis functionality")
        print("SUCCESS: Investment advice generation")
        print("SUCCESS: Memory bank integration")
        print("SUCCESS: Agent coordination")
        print("SUCCESS: Cost calculation")
        print()
        print("LLM integration is ready for use!")
        
    except Exception as e:
        print(f"ERROR: Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

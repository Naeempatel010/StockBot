"""
Test script for the distributed memory bank system and agent coordination.
"""
import asyncio
import json
from datetime import datetime
from pathlib import Path

from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator, CoordinationRequestType, RequestStatus
from agents.user_agent import UserAgent
from agents.user_sentiment_agent import UserSentimentAgent
from master_agent import MasterAgent


def test_memory_bank_basic_operations():
    """Test basic memory bank operations."""
    print("=== Testing Memory Bank Basic Operations ===")
    
    # Create memory bank
    memory_bank = MemoryBank()
    
    # Store some test memories
    memory_id1 = memory_bank.store_memory(
        agent_id="test-agent-1",
        memory_type=MemoryType.USER_PROFILE,
        user_id="user123",
        title="Test User Profile",
        content={"name": "John Doe", "risk_level": "moderate"},
        tags=["test", "user_profile"],
        priority=MemoryPriority.HIGH
    )
    print(f"Stored memory 1: {memory_id1}")
    
    memory_id2 = memory_bank.store_memory(
        agent_id="test-agent-2",
        memory_type=MemoryType.SENTIMENT_DATA,
        user_id="user123",
        title="Test Sentiment",
        content={"sentiment": "positive", "confidence": 0.8},
        tags=["test", "sentiment"],
        priority=MemoryPriority.MEDIUM
    )
    print(f"Stored memory 2: {memory_id2}")
    
    # Retrieve memories
    memory1 = memory_bank.retrieve_memory(memory_id1)
    print(f"Retrieved memory 1: {memory1.title if memory1 else 'Not found'}")
    
    # Search memories
    user_memories = memory_bank.search_memories(user_id="user123")
    print(f"Found {len(user_memories)} memories for user123")
    
    # Get user context
    context = memory_bank.get_user_context("user123")
    print(f"User context types: {list(context.keys())}")
    
    # Get stats
    stats = memory_bank.get_memory_stats()
    print(f"Memory bank stats: {json.dumps(stats, indent=2)}")
    
    print("Memory bank basic operations test completed!\n")


def test_agent_coordination():
    """Test agent coordination system."""
    print("=== Testing Agent Coordination ===")
    
    # Create coordinator and memory bank
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    
    # Register test agents
    coordinator.register_agent("test-agent-1", ["user_profile_management", "portfolio_tracking"])
    coordinator.register_agent("test-agent-2", ["sentiment_analysis", "emotional_state_tracking"])
    
    # Create a coordination request
    request_id = coordinator.request_coordination(
        requester_agent="test-agent-1",
        target_agent="test-agent-2",
        request_type=CoordinationRequestType.SENTIMENT_REQUEST,
        user_id="user123",
        title="Test Sentiment Request",
        description="Request sentiment analysis for user123",
        required_data=["sentiment_analysis"],
        priority=MemoryPriority.HIGH
    )
    print(f"Created coordination request: {request_id}")
    
    # Check pending requests
    pending = coordinator.get_pending_requests("test-agent-2")
    print(f"Pending requests for test-agent-2: {len(pending)}")
    
    # Respond to request
    success = coordinator.respond_to_request(
        request_id=request_id,
        responding_agent="test-agent-2",
        response_data={"sentiment": "positive", "confidence": 0.9}
    )
    print(f"Response sent: {success}")
    
    # Check request status
    request = coordinator.get_request_status(request_id)
    print(f"Request status: {request.status if request else 'Not found'}")
    
    # Get coordination stats
    stats = coordinator.get_coordination_stats()
    print(f"Coordination stats: {json.dumps(stats, indent=2)}")
    
    print("Agent coordination test completed!\n")


def test_agent_integration():
    """Test integration between agents and memory bank."""
    print("=== Testing Agent Integration ===")
    
    # Create shared memory bank and coordinator
    memory_bank = MemoryBank()
    coordinator = AgentCoordinator(memory_bank)
    
    # Create agents with shared memory bank
    user_agent = UserAgent(memory_bank=memory_bank, coordinator=coordinator)
    sentiment_agent = UserSentimentAgent(memory_bank=memory_bank, coordinator=coordinator)
    master_agent = MasterAgent(memory_bank=memory_bank, coordinator=coordinator)
    
    # Create a test user
    user_id = "test_user_001"
    profile = user_agent.create_user_profile(
        user_id=user_id,
        name="Test User",
        age=30,
        income=75000.0,
        risk_level="moderate",
        experience_level="intermediate",
        investment_goals=["retirement", "wealth_building"],
        time_horizon_years=20,
        portfolio_value=50000.0,
        monthly_investment=1000,
        current_holdings=[
            {"symbol": "AAPL", "shares": 10, "purchase_price": 150.0},
            {"symbol": "GOOGL", "shares": 5, "purchase_price": 2500.0}
        ]
    )
    print(f"Created user profile: {profile.name}")
    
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
    print(f"Generated analysis: {analysis.get('analysis_type', 'unknown')}")
    
    # Test inter-agent communication
    print("\n--- Testing Inter-Agent Communication ---")
    
    # User agent requests sentiment analysis
    request_id = user_agent.request_sentiment_analysis(user_id)
    print(f"User agent requested sentiment analysis: {request_id}")
    
    # User agent requests portfolio analysis
    request_id2 = user_agent.request_portfolio_analysis(user_id)
    print(f"User agent requested portfolio analysis: {request_id2}")
    
    # Get user context from other agents
    context = user_agent.get_user_context_from_other_agents(user_id)
    print(f"User context from other agents: {len(context)} types")
    
    # Search memory bank
    memories = memory_bank.search_memories(user_id=user_id)
    print(f"Found {len(memories)} memories for user")
    
    # Get memory bank stats
    stats = memory_bank.get_memory_stats()
    print(f"Memory bank stats: {json.dumps(stats, indent=2)}")
    
    print("Agent integration test completed!\n")


def test_memory_persistence():
    """Test memory persistence across sessions."""
    print("=== Testing Memory Persistence ===")
    
    # Create memory bank and store some data
    memory_bank1 = MemoryBank()
    memory_id = memory_bank1.store_memory(
        agent_id="persistence-test",
        memory_type=MemoryType.SHARED_KNOWLEDGE,
        user_id="user456",
        title="Persistence Test Memory",
        content={"test": "data", "timestamp": datetime.now().isoformat()},
        tags=["persistence", "test"],
        priority=MemoryPriority.HIGH
    )
    print(f"Stored memory in session 1: {memory_id}")
    
    # Create new memory bank instance (simulates new session)
    memory_bank2 = MemoryBank()
    
    # Try to retrieve the memory
    retrieved_memory = memory_bank2.retrieve_memory(memory_id)
    if retrieved_memory:
        print(f"Successfully retrieved memory in session 2: {retrieved_memory.title}")
        print(f"Memory content: {retrieved_memory.content}")
    else:
        print("Failed to retrieve memory in session 2")
    
    print("Memory persistence test completed!\n")


def test_memory_expiration():
    """Test memory expiration functionality."""
    print("=== Testing Memory Expiration ===")
    
    memory_bank = MemoryBank()
    
    # Store memory with short expiration
    memory_id = memory_bank.store_memory(
        agent_id="expiration-test",
        memory_type=MemoryType.CONTEXT,
        user_id="user789",
        title="Expiring Memory",
        content={"expires": "soon"},
        tags=["expiration", "test"],
        priority=MemoryPriority.LOW,
        expires_in_hours=0.001  # Expires in ~3.6 seconds
    )
    print(f"Stored expiring memory: {memory_id}")
    
    # Retrieve immediately (should work)
    memory = memory_bank.retrieve_memory(memory_id)
    print(f"Immediate retrieval: {'Success' if memory else 'Failed'}")
    
    # Wait a bit and try again
    import time
    time.sleep(5)
    
    memory = memory_bank.retrieve_memory(memory_id)
    print(f"Retrieval after delay: {'Success' if memory else 'Failed (expired)'}")
    
    # Cleanup expired memories
    cleaned = memory_bank.cleanup_expired()
    print(f"Cleaned up {cleaned} expired memories")
    
    print("Memory expiration test completed!\n")


def main():
    """Run all memory system tests."""
    print("Testing Distributed Memory Bank System")
    print("=" * 50)
    
    try:
        # Run tests
        test_memory_bank_basic_operations()
        test_agent_coordination()
        test_agent_integration()
        test_memory_persistence()
        test_memory_expiration()
        
        print("SUCCESS: All memory system tests completed successfully!")
        
    except Exception as e:
        print(f"ERROR: Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

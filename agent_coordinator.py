"""
Agent Coordinator for inter-agent communication and memory coordination.
Enables agents to discover and coordinate with each other through the memory bank.
"""
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum

from memory_bank import MemoryBank, MemoryType, MemoryPriority, MemoryEntry


class CoordinationRequestType(str, Enum):
    """Types of coordination requests between agents."""
    DATA_REQUEST = "data_request"
    ANALYSIS_REQUEST = "analysis_request"
    SENTIMENT_REQUEST = "sentiment_request"
    RECOMMENDATION_REQUEST = "recommendation_request"
    CONTEXT_SHARE = "context_share"
    COLLABORATION = "collaboration"


class RequestStatus(str, Enum):
    """Status of coordination requests."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    EXPIRED = "expired"


@dataclass
class CoordinationRequest:
    """A request for coordination between agents."""
    id: str
    requester_agent: str
    target_agent: str
    request_type: CoordinationRequestType
    user_id: Optional[str]
    title: str
    description: str
    required_data: List[str]  # List of required data types
    priority: MemoryPriority
    created_at: datetime
    expires_at: datetime
    status: RequestStatus = RequestStatus.PENDING
    response_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def is_expired(self) -> bool:
        """Check if the request has expired."""
        return datetime.now() > self.expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            'id': self.id,
            'requester_agent': self.requester_agent,
            'target_agent': self.target_agent,
            'request_type': self.request_type.value,
            'user_id': self.user_id,
            'title': self.title,
            'description': self.description,
            'required_data': self.required_data,
            'priority': self.priority.value,
            'created_at': self.created_at.isoformat(),
            'expires_at': self.expires_at.isoformat(),
            'status': self.status.value,
            'response_data': self.response_data,
            'error_message': self.error_message,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CoordinationRequest':
        """Create from dictionary."""
        data['request_type'] = CoordinationRequestType(data['request_type'])
        data['priority'] = MemoryPriority(data['priority'])
        data['status'] = RequestStatus(data['status'])
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['expires_at'] = datetime.fromisoformat(data['expires_at'])
        return cls(**data)


class AgentCoordinator:
    """
    Coordinates communication and data sharing between agents.
    Manages requests, responses, and context sharing through the memory bank.
    """
    
    def __init__(self, memory_bank: MemoryBank = None):
        self.memory_bank = memory_bank or MemoryBank()
        self.agent_capabilities: Dict[str, List[str]] = {}
        self.active_requests: Dict[str, CoordinationRequest] = {}
        self.agent_handlers: Dict[str, Callable] = {}
        self._register_default_agents()
    
    def _register_default_agents(self) -> None:
        """Register default agent capabilities."""
        self.agent_capabilities = {
            "user-agent": [
                "user_profile_management",
                "portfolio_tracking",
                "stock_holdings",
                "user_data"
            ],
            "sentiment-agent": [
                "sentiment_analysis",
                "emotional_state_tracking",
                "market_sentiment",
                "user_concerns"
            ],
            "master-agent": [
                "portfolio_analysis",
                "risk_assessment",
                "recommendations",
                "comprehensive_reports",
                "system_coordination"
            ]
        }
    
    def register_agent(
        self,
        agent_id: str,
        capabilities: List[str],
        handler: Callable = None
    ) -> None:
        """
        Register an agent with its capabilities.
        
        Args:
            agent_id: Unique identifier for the agent
            capabilities: List of capabilities this agent provides
            handler: Optional handler function for processing requests
        """
        self.agent_capabilities[agent_id] = capabilities
        if handler:
            self.agent_handlers[agent_id] = handler
        
        # Subscribe agent to relevant memory types
        memory_types = self._get_memory_types_for_capabilities(capabilities)
        self.memory_bank.subscribe_agent(agent_id, memory_types)
    
    def _get_memory_types_for_capabilities(self, capabilities: List[str]) -> List[MemoryType]:
        """Map agent capabilities to memory types."""
        capability_mapping = {
            "user_profile_management": MemoryType.USER_PROFILE,
            "portfolio_tracking": MemoryType.PORTFOLIO_DATA,
            "stock_holdings": MemoryType.PORTFOLIO_DATA,
            "user_data": MemoryType.USER_PROFILE,
            "sentiment_analysis": MemoryType.SENTIMENT_DATA,
            "emotional_state_tracking": MemoryType.SENTIMENT_DATA,
            "market_sentiment": MemoryType.SENTIMENT_DATA,
            "user_concerns": MemoryType.SENTIMENT_DATA,
            "portfolio_analysis": MemoryType.ANALYSIS_RESULT,
            "risk_assessment": MemoryType.ANALYSIS_RESULT,
            "recommendations": MemoryType.RECOMMENDATION,
            "comprehensive_reports": MemoryType.ANALYSIS_RESULT,
            "system_coordination": MemoryType.SHARED_KNOWLEDGE
        }
        
        memory_types = []
        for capability in capabilities:
            if capability in capability_mapping:
                memory_type = capability_mapping[capability]
                if memory_type not in memory_types:
                    memory_types.append(memory_type)
        
        return memory_types
    
    def request_coordination(
        self,
        requester_agent: str,
        target_agent: str,
        request_type: CoordinationRequestType,
        user_id: Optional[str],
        title: str,
        description: str,
        required_data: List[str] = None,
        priority: MemoryPriority = MemoryPriority.MEDIUM,
        expires_in_hours: int = 24
    ) -> str:
        """
        Create a coordination request between agents.
        
        Args:
            requester_agent: ID of the agent making the request
            target_agent: ID of the agent to handle the request
            request_type: Type of coordination request
            user_id: Associated user ID
            title: Human-readable title
            description: Detailed description of the request
            required_data: List of required data types
            priority: Priority level
            expires_in_hours: Hours until request expires
            
        Returns:
            Request ID for tracking
        """
        import uuid
        request_id = str(uuid.uuid4())
        expires_at = datetime.now() + timedelta(hours=expires_in_hours)
        
        request = CoordinationRequest(
            id=request_id,
            requester_agent=requester_agent,
            target_agent=target_agent,
            request_type=request_type,
            user_id=user_id,
            title=title,
            description=description,
            required_data=required_data or [],
            priority=priority,
            created_at=datetime.now(),
            expires_at=expires_at
        )
        
        self.active_requests[request_id] = request
        
        # Store request in memory bank for persistence
        self.memory_bank.store_memory(
            agent_id=requester_agent,
            memory_type=MemoryType.SHARED_KNOWLEDGE,
            user_id=user_id,
            title=f"Coordination Request: {title}",
            content=request.to_dict(),
            tags=["coordination_request", request_type.value],
            priority=priority,
            expires_in_hours=expires_in_hours
        )
        
        # Notify target agent if it has a handler
        if target_agent in self.agent_handlers:
            try:
                self.agent_handlers[target_agent](request)
            except Exception as e:
                print(f"Error notifying agent {target_agent}: {e}")
        
        return request_id
    
    def respond_to_request(
        self,
        request_id: str,
        responding_agent: str,
        response_data: Dict[str, Any],
        error_message: str = None
    ) -> bool:
        """
        Respond to a coordination request.
        
        Args:
            request_id: ID of the request to respond to
            responding_agent: ID of the agent responding
            response_data: Response data
            error_message: Error message if request failed
            
        Returns:
            True if response was successful
        """
        if request_id not in self.active_requests:
            return False
        
        request = self.active_requests[request_id]
        
        # Verify the responding agent is the target
        if request.target_agent != responding_agent:
            return False
        
        # Check if request is still valid
        if request.is_expired():
            request.status = RequestStatus.EXPIRED
            return False
        
        # Update request with response
        request.status = RequestStatus.COMPLETED if not error_message else RequestStatus.FAILED
        request.response_data = response_data
        request.error_message = error_message
        
        # Store response in memory bank
        self.memory_bank.store_memory(
            agent_id=responding_agent,
            memory_type=MemoryType.SHARED_KNOWLEDGE,
            user_id=request.user_id,
            title=f"Response to: {request.title}",
            content={
                "request_id": request_id,
                "response_data": response_data,
                "error_message": error_message,
                "original_request": request.to_dict()
            },
            tags=["coordination_response", request.request_type.value],
            priority=request.priority
        )
        
        return True
    
    def get_pending_requests(self, agent_id: str) -> List[CoordinationRequest]:
        """Get all pending requests for a specific agent."""
        pending = []
        for request in self.active_requests.values():
            if (request.target_agent == agent_id and 
                request.status == RequestStatus.PENDING and 
                not request.is_expired()):
                pending.append(request)
        return pending
    
    def get_request_status(self, request_id: str) -> Optional[CoordinationRequest]:
        """Get the status of a specific request."""
        return self.active_requests.get(request_id)
    
    def find_agent_for_capability(
        self,
        capability: str,
        exclude_agent: str = None
    ) -> Optional[str]:
        """
        Find an agent that has a specific capability.
        
        Args:
            capability: Capability to search for
            exclude_agent: Agent to exclude from search
            
        Returns:
            Agent ID with the capability, or None
        """
        for agent_id, capabilities in self.agent_capabilities.items():
            if agent_id == exclude_agent:
                continue
            if capability in capabilities:
                return agent_id
        return None
    
    def get_user_context_from_agents(
        self,
        user_id: str,
        requesting_agent: str,
        required_capabilities: List[str] = None
    ) -> Dict[str, Any]:
        """
        Get comprehensive user context from all relevant agents.
        
        Args:
            user_id: User ID to get context for
            requesting_agent: Agent requesting the context
            required_capabilities: Specific capabilities needed
            
        Returns:
            Dictionary with context from all agents
        """
        context = {}
        
        # Get context from memory bank
        memory_context = self.memory_bank.get_user_context(user_id, requesting_agent)
        context.update(memory_context)
        
        # If specific capabilities are required, request from agents
        if required_capabilities:
            for capability in required_capabilities:
                target_agent = self.find_agent_for_capability(capability, requesting_agent)
                if target_agent:
                    # Create a coordination request for the specific capability
                    request_id = self.request_coordination(
                        requester_agent=requesting_agent,
                        target_agent=target_agent,
                        request_type=CoordinationRequestType.DATA_REQUEST,
                        user_id=user_id,
                        title=f"Request {capability} for user {user_id}",
                        description=f"Requesting {capability} data for user {user_id}",
                        required_data=[capability],
                        priority=MemoryPriority.HIGH,
                        expires_in_hours=1
                    )
                    
                    # Store the request ID for tracking
                    if "pending_requests" not in context:
                        context["pending_requests"] = []
                    context["pending_requests"].append(request_id)
        
        return context
    
    def share_context(
        self,
        sharing_agent: str,
        user_id: str,
        context_data: Dict[str, Any],
        target_agents: List[str] = None,
        memory_type: MemoryType = MemoryType.CONTEXT,
        priority: MemoryPriority = MemoryPriority.MEDIUM
    ) -> str:
        """
        Share context data with other agents.
        
        Args:
            sharing_agent: Agent sharing the context
            user_id: Associated user ID
            context_data: Context data to share
            target_agents: Specific agents to share with (None for all)
            memory_type: Type of memory to store
            priority: Priority level
            
        Returns:
            Memory ID of the shared context
        """
        # Store in memory bank
        memory_id = self.memory_bank.store_memory(
            agent_id=sharing_agent,
            memory_type=memory_type,
            user_id=user_id,
            title=f"Shared context from {sharing_agent}",
            content=context_data,
            tags=["shared_context", sharing_agent],
            priority=priority
        )
        
        # If specific target agents are specified, create coordination requests
        if target_agents:
            for target_agent in target_agents:
                self.request_coordination(
                    requester_agent=sharing_agent,
                    target_agent=target_agent,
                    request_type=CoordinationRequestType.CONTEXT_SHARE,
                    user_id=user_id,
                    title=f"Context shared from {sharing_agent}",
                    description=f"New context data available from {sharing_agent}",
                    required_data=[],
                    priority=priority,
                    expires_in_hours=24
                )
        
        return memory_id
    
    def cleanup_expired_requests(self) -> int:
        """Remove expired requests from the coordinator."""
        expired_ids = []
        for request_id, request in self.active_requests.items():
            if request.is_expired():
                request.status = RequestStatus.EXPIRED
                expired_ids.append(request_id)
        
        for request_id in expired_ids:
            del self.active_requests[request_id]
        
        return len(expired_ids)
    
    def get_coordination_stats(self) -> Dict[str, Any]:
        """Get statistics about coordination activity."""
        stats = {
            "total_requests": len(self.active_requests),
            "requests_by_status": {},
            "requests_by_type": {},
            "registered_agents": len(self.agent_capabilities),
            "active_handlers": len(self.agent_handlers)
        }
        
        for request in self.active_requests.values():
            # Count by status
            status = request.status.value
            stats["requests_by_status"][status] = stats["requests_by_status"].get(status, 0) + 1
            
            # Count by type
            req_type = request.request_type.value
            stats["requests_by_type"][req_type] = stats["requests_by_type"].get(req_type, 0) + 1
        
        return stats
    
    def get_agent_capabilities(self, agent_id: str) -> List[str]:
        """Get capabilities of a specific agent."""
        return self.agent_capabilities.get(agent_id, [])
    
    def list_available_agents(self) -> Dict[str, List[str]]:
        """List all registered agents and their capabilities."""
        return self.agent_capabilities.copy()

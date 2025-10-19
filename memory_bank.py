"""
Distributed Memory Bank System for Stock Agent coordination.
Enables agents to store and retrieve context from each other.
"""
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum

from config.config import DATA_DIR


class MemoryType(str, Enum):
    """Types of memory that can be stored."""
    USER_PROFILE = "user_profile"
    PORTFOLIO_DATA = "portfolio_data"
    SENTIMENT_DATA = "sentiment_data"
    ANALYSIS_RESULT = "analysis_result"
    RECOMMENDATION = "recommendation"
    MARKET_DATA = "market_data"
    CONTEXT = "context"
    SHARED_KNOWLEDGE = "shared_knowledge"


class MemoryPriority(str, Enum):
    """Priority levels for memory storage."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class MemoryEntry:
    """A single memory entry in the distributed memory bank."""
    id: str
    agent_id: str
    memory_type: MemoryType
    priority: MemoryPriority
    user_id: Optional[str]
    title: str
    content: Dict[str, Any]
    tags: List[str]
    created_at: datetime
    expires_at: Optional[datetime]
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        data['expires_at'] = self.expires_at.isoformat() if self.expires_at else None
        data['last_accessed'] = self.last_accessed.isoformat() if self.last_accessed else None
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MemoryEntry':
        """Create from dictionary."""
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['expires_at'] = datetime.fromisoformat(data['expires_at']) if data['expires_at'] else None
        data['last_accessed'] = datetime.fromisoformat(data['last_accessed']) if data['last_accessed'] else None
        return cls(**data)
    
    def is_expired(self) -> bool:
        """Check if memory entry has expired."""
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at
    
    def access(self) -> None:
        """Record access to this memory entry."""
        self.access_count += 1
        self.last_accessed = datetime.now()


class MemoryBank:
    """
    Distributed memory bank for agent coordination.
    Stores and retrieves context that agents can share.
    """
    
    def __init__(self, data_file: Path = None):
        self.data_file = data_file or DATA_DIR / "memory_bank.json"
        self.memories: Dict[str, MemoryEntry] = {}
        self.agent_subscriptions: Dict[str, List[str]] = {}  # agent_id -> memory_type subscriptions
        self._load_memories()
    
    def _load_memories(self) -> None:
        """Load memories from JSON file."""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    for memory_id, memory_data in data.get('memories', {}).items():
                        self.memories[memory_id] = MemoryEntry.from_dict(memory_data)
                    self.agent_subscriptions = data.get('agent_subscriptions', {})
            except (json.JSONDecodeError, KeyError, ValueError) as e:
                print(f"Error loading memory bank: {e}")
                self.memories = {}
                self.agent_subscriptions = {}
    
    def _save_memories(self) -> None:
        """Save memories to JSON file."""
        try:
            data = {
                'memories': {memory_id: memory.to_dict() for memory_id, memory in self.memories.items()},
                'agent_subscriptions': self.agent_subscriptions,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving memory bank: {e}")
    
    def store_memory(
        self,
        agent_id: str,
        memory_type: MemoryType,
        user_id: Optional[str],
        title: str,
        content: Dict[str, Any],
        tags: List[str] = None,
        priority: MemoryPriority = MemoryPriority.MEDIUM,
        expires_in_hours: Optional[int] = None,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Store a memory entry in the distributed memory bank.
        
        Args:
            agent_id: ID of the agent storing the memory
            memory_type: Type of memory being stored
            user_id: Associated user ID (if any)
            title: Human-readable title for the memory
            content: The actual memory content
            tags: Tags for categorization and search
            priority: Priority level for the memory
            expires_in_hours: Hours until memory expires (None for permanent)
            metadata: Additional metadata
            
        Returns:
            Memory ID for later retrieval
        """
        memory_id = str(uuid.uuid4())
        expires_at = None
        if expires_in_hours:
            expires_at = datetime.now() + timedelta(hours=expires_in_hours)
        
        memory = MemoryEntry(
            id=memory_id,
            agent_id=agent_id,
            memory_type=memory_type,
            priority=priority,
            user_id=user_id,
            title=title,
            content=content,
            tags=tags or [],
            created_at=datetime.now(),
            expires_at=expires_at,
            metadata=metadata or {}
        )
        
        self.memories[memory_id] = memory
        self._save_memories()
        
        # Notify subscribed agents
        self._notify_subscribers(memory)
        
        return memory_id
    
    def retrieve_memory(
        self,
        memory_id: str,
        agent_id: str = None
    ) -> Optional[MemoryEntry]:
        """
        Retrieve a specific memory by ID.
        
        Args:
            memory_id: ID of the memory to retrieve
            agent_id: ID of the agent requesting the memory
            
        Returns:
            MemoryEntry if found and not expired, None otherwise
        """
        if memory_id not in self.memories:
            return None
        
        memory = self.memories[memory_id]
        
        # Check if expired
        if memory.is_expired():
            del self.memories[memory_id]
            self._save_memories()
            return None
        
        # Record access
        memory.access()
        self._save_memories()
        
        return memory
    
    def search_memories(
        self,
        agent_id: str = None,
        memory_type: MemoryType = None,
        user_id: str = None,
        tags: List[str] = None,
        priority: MemoryPriority = None,
        limit: int = 10,
        include_expired: bool = False
    ) -> List[MemoryEntry]:
        """
        Search for memories based on various criteria.
        
        Args:
            agent_id: Filter by agent ID
            memory_type: Filter by memory type
            user_id: Filter by user ID
            tags: Filter by tags (any match)
            priority: Filter by priority level
            limit: Maximum number of results
            include_expired: Whether to include expired memories
            
        Returns:
            List of matching MemoryEntry objects
        """
        results = []
        
        for memory in self.memories.values():
            # Skip expired memories unless requested
            if not include_expired and memory.is_expired():
                continue
            
            # Apply filters
            if agent_id and memory.agent_id != agent_id:
                continue
            if memory_type and memory.memory_type != memory_type:
                continue
            if user_id and memory.user_id != user_id:
                continue
            if priority and memory.priority != priority:
                continue
            if tags and not any(tag in memory.tags for tag in tags):
                continue
            
            results.append(memory)
        
        # Sort by priority and creation time
        priority_order = {MemoryPriority.CRITICAL: 4, MemoryPriority.HIGH: 3, 
                         MemoryPriority.MEDIUM: 2, MemoryPriority.LOW: 1}
        results.sort(key=lambda m: (priority_order[m.priority], m.created_at), reverse=True)
        
        return results[:limit]
    
    def get_user_context(
        self,
        user_id: str,
        agent_id: str = None,
        memory_types: List[MemoryType] = None
    ) -> Dict[str, List[MemoryEntry]]:
        """
        Get all context for a specific user.
        
        Args:
            user_id: User ID to get context for
            agent_id: Agent requesting the context
            memory_types: Specific memory types to retrieve
            
        Returns:
            Dictionary mapping memory types to lists of memories
        """
        context = {}
        
        for memory in self.memories.values():
            if memory.user_id != user_id or memory.is_expired():
                continue
            
            if memory_types and memory.memory_type not in memory_types:
                continue
            
            if memory.memory_type not in context:
                context[memory.memory_type] = []
            
            context[memory.memory_type].append(memory)
            memory.access()
        
        self._save_memories()
        return context
    
    def subscribe_agent(
        self,
        agent_id: str,
        memory_types: List[MemoryType]
    ) -> None:
        """
        Subscribe an agent to specific memory types.
        
        Args:
            agent_id: ID of the agent to subscribe
            memory_types: Memory types to subscribe to
        """
        self.agent_subscriptions[agent_id] = memory_types
        self._save_memories()
    
    def unsubscribe_agent(self, agent_id: str) -> None:
        """Unsubscribe an agent from all memory types."""
        if agent_id in self.agent_subscriptions:
            del self.agent_subscriptions[agent_id]
            self._save_memories()
    
    def _notify_subscribers(self, memory: MemoryEntry) -> None:
        """Notify subscribed agents about new memory."""
        # This could be extended to send actual notifications
        # For now, we just log the notification
        for agent_id, subscribed_types in self.agent_subscriptions.items():
            if memory.memory_type in subscribed_types:
                print(f"Notified agent {agent_id} about new {memory.memory_type} memory: {memory.title}")
    
    def cleanup_expired(self) -> int:
        """
        Remove expired memories from the bank.
        
        Returns:
            Number of memories removed
        """
        expired_ids = []
        for memory_id, memory in self.memories.items():
            if memory.is_expired():
                expired_ids.append(memory_id)
        
        for memory_id in expired_ids:
            del self.memories[memory_id]
        
        if expired_ids:
            self._save_memories()
        
        return len(expired_ids)
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get statistics about the memory bank."""
        stats = {
            "total_memories": len(self.memories),
            "memories_by_type": {},
            "memories_by_priority": {},
            "memories_by_agent": {},
            "expired_memories": 0,
            "subscribed_agents": len(self.agent_subscriptions)
        }
        
        for memory in self.memories.values():
            # Count by type
            memory_type_value = memory.memory_type.value if hasattr(memory.memory_type, 'value') else str(memory.memory_type)
            stats["memories_by_type"][memory_type_value] = \
                stats["memories_by_type"].get(memory_type_value, 0) + 1
            
            # Count by priority
            priority_value = memory.priority.value if hasattr(memory.priority, 'value') else str(memory.priority)
            stats["memories_by_priority"][priority_value] = \
                stats["memories_by_priority"].get(priority_value, 0) + 1
            
            # Count by agent
            stats["memories_by_agent"][memory.agent_id] = \
                stats["memories_by_agent"].get(memory.agent_id, 0) + 1
            
            # Count expired
            if memory.is_expired():
                stats["expired_memories"] += 1
        
        return stats
    
    def get_agent_memories(self, agent_id: str) -> List[MemoryEntry]:
        """Get all memories created by a specific agent."""
        return [memory for memory in self.memories.values() 
                if memory.agent_id == agent_id and not memory.is_expired()]
    
    def delete_memory(self, memory_id: str, agent_id: str = None) -> bool:
        """
        Delete a memory entry.
        
        Args:
            memory_id: ID of memory to delete
            agent_id: Agent requesting deletion (for authorization)
            
        Returns:
            True if deleted, False if not found or not authorized
        """
        if memory_id not in self.memories:
            return False
        
        memory = self.memories[memory_id]
        
        # Check authorization (only creator can delete)
        if agent_id and memory.agent_id != agent_id:
            return False
        
        del self.memories[memory_id]
        self._save_memories()
        return True

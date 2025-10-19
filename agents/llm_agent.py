"""
LLM Agent - Natural Language Processing and AI-powered analysis.
Integrates with various LLM providers for intelligent conversation and analysis.
"""
import json
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from pathlib import Path
from dataclasses import dataclass
from enum import Enum

from memory_bank import MemoryBank, MemoryType, MemoryPriority
from agent_coordinator import AgentCoordinator, CoordinationRequestType


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    LOCAL = "local"
    AZURE_OPENAI = "azure_openai"


class ConversationType(str, Enum):
    """Types of conversations."""
    PORTFOLIO_ANALYSIS = "portfolio_analysis"
    INVESTMENT_ADVICE = "investment_advice"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    RISK_ASSESSMENT = "risk_assessment"
    GENERAL_QUERY = "general_query"
    SYSTEM_INTERACTION = "system_interaction"


@dataclass
class LLMResponse:
    """Response from LLM."""
    content: str
    provider: LLMProvider
    model: str
    conversation_type: ConversationType
    user_id: Optional[str]
    timestamp: datetime
    tokens_used: Optional[int] = None
    cost: Optional[float] = None
    confidence: Optional[float] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            'content': self.content,
            'provider': self.provider.value,
            'model': self.model,
            'conversation_type': self.conversation_type.value,
            'user_id': self.user_id,
            'timestamp': self.timestamp.isoformat(),
            'tokens_used': self.tokens_used,
            'cost': self.cost,
            'confidence': self.confidence,
            'metadata': self.metadata
        }


class LLMAgent:
    """
    LLM Agent for natural language processing and AI-powered analysis.
    
    Integrates with various LLM providers to provide intelligent conversation,
    analysis, and recommendations for the Stock Agent system.
    """
    
    def __init__(self, memory_bank: MemoryBank = None, coordinator: AgentCoordinator = None):
        self.memory_bank = memory_bank or MemoryBank()
        self.coordinator = coordinator or AgentCoordinator(self.memory_bank)
        self.agent_id = "llm-agent"
        self.conversation_history: Dict[str, List[LLMResponse]] = {}
        self.llm_config = self._load_llm_config()
        self._register_with_coordinator()
    
    def _load_llm_config(self) -> Dict[str, Any]:
        """Load LLM configuration."""
        config_file = Path("config/llm_config.json")
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading LLM config: {e}")
        
        # Default configuration
        return {
            "default_provider": "openai",
            "providers": {
                "openai": {
                    "api_key": None,
                    "model": "gpt-4",
                    "max_tokens": 2000,
                    "temperature": 0.7
                },
                "anthropic": {
                    "api_key": None,
                    "model": "claude-3-sonnet-20240229",
                    "max_tokens": 2000,
                    "temperature": 0.7
                },
                "google": {
                    "api_key": None,
                    "model": "gemini-pro",
                    "max_tokens": 2000,
                    "temperature": 0.7
                },
                "local": {
                    "base_url": "http://localhost:11434",
                    "model": "llama2",
                    "max_tokens": 2000,
                    "temperature": 0.7
                }
            },
            "system_prompts": {
                "portfolio_analysis": "You are a professional financial advisor specializing in portfolio analysis. Provide detailed, accurate, and actionable insights.",
                "investment_advice": "You are an expert investment advisor. Give sound, risk-aware investment recommendations based on the user's profile and market conditions.",
                "sentiment_analysis": "You are a behavioral finance expert. Analyze user sentiment and emotions to provide insights on their investment psychology.",
                "risk_assessment": "You are a risk management specialist. Assess and explain investment risks clearly and comprehensively.",
                "general_query": "You are a helpful financial assistant. Answer questions about investments, markets, and financial planning.",
                "system_interaction": "You are an AI assistant for a stock portfolio management system. Help users interact with the system effectively."
            }
        }
    
    def _register_with_coordinator(self) -> None:
        """Register this agent with the coordinator."""
        capabilities = [
            "natural_language_processing",
            "conversation_management",
            "ai_analysis",
            "investment_advice",
            "sentiment_analysis",
            "risk_assessment",
            "portfolio_analysis"
        ]
        self.coordinator.register_agent(self.agent_id, capabilities, self._handle_coordination_request)
    
    def _handle_coordination_request(self, request) -> None:
        """Handle coordination requests from other agents."""
        try:
            if request.request_type == CoordinationRequestType.DATA_REQUEST:
                if "natural_language_processing" in request.required_data:
                    # Provide conversation history or analysis
                    if request.user_id:
                        history = self.get_conversation_history(request.user_id)
                        response_data = {
                            "conversation_history": [r.to_dict() for r in history],
                            "latest_response": history[-1].to_dict() if history else None
                        }
                        self.coordinator.respond_to_request(request.id, self.agent_id, response_data)
        except Exception as e:
            self.coordinator.respond_to_request(request.id, self.agent_id, None, str(e))
    
    async def chat(
        self,
        message: str,
        user_id: Optional[str] = None,
        conversation_type: ConversationType = ConversationType.GENERAL_QUERY,
        provider: Optional[LLMProvider] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> LLMResponse:
        """
        Chat with the LLM agent.
        
        Args:
            message: User message
            user_id: User identifier
            conversation_type: Type of conversation
            provider: LLM provider to use
            context: Additional context for the conversation
            
        Returns:
            LLMResponse object
        """
        provider = provider or LLMProvider(self.llm_config["default_provider"])
        
        # Get system prompt for conversation type
        system_prompt = self.llm_config["system_prompts"].get(conversation_type.value, 
                                                             self.llm_config["system_prompts"]["general_query"])
        
        # Build conversation context
        conversation_context = self._build_conversation_context(user_id, conversation_type, context)
        
        # Call LLM provider
        response = await self._call_llm_provider(
            message=message,
            system_prompt=system_prompt,
            conversation_context=conversation_context,
            provider=provider,
            conversation_type=conversation_type
        )
        
        # Store response
        self._store_response(response, user_id)
        
        # Store in memory bank
        self.memory_bank.store_memory(
            agent_id=self.agent_id,
            memory_type=MemoryType.SHARED_KNOWLEDGE,
            user_id=user_id,
            title=f"LLM Conversation: {conversation_type.value}",
            content=response.to_dict(),
            tags=["llm_conversation", conversation_type.value, provider.value],
            priority=MemoryPriority.MEDIUM
        )
        
        # Share context with other agents
        self.coordinator.share_context(
            sharing_agent=self.agent_id,
            user_id=user_id,
            context_data={
                "llm_conversation_completed": True,
                "conversation_type": conversation_type.value,
                "provider": provider.value,
                "response_length": len(response.content),
                "confidence": response.confidence
            },
            memory_type=MemoryType.CONTEXT,
            priority=MemoryPriority.MEDIUM
        )
        
        return response
    
    def _build_conversation_context(
        self,
        user_id: Optional[str],
        conversation_type: ConversationType,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build conversation context from user data and system state."""
        context_parts = []
        
        # Add user profile context if available
        if user_id:
            user_context = self.memory_bank.get_user_context(user_id)
            if user_context:
                context_parts.append("User Profile Context:")
                for memory_type, memories in user_context.items():
                    if memories:
                        latest_memory = memories[-1]
                        context_parts.append(f"- {memory_type.value}: {str(latest_memory.content)[:200]}...")
        
        # Add conversation type specific context
        if conversation_type == ConversationType.PORTFOLIO_ANALYSIS:
            context_parts.append("Focus on portfolio analysis, risk assessment, and investment recommendations.")
        elif conversation_type == ConversationType.SENTIMENT_ANALYSIS:
            context_parts.append("Focus on user sentiment, emotions, and behavioral finance insights.")
        elif conversation_type == ConversationType.RISK_ASSESSMENT:
            context_parts.append("Focus on risk analysis, diversification, and risk management strategies.")
        
        # Add additional context
        if context:
            context_parts.append("Additional Context:")
            for key, value in context.items():
                context_parts.append(f"- {key}: {value}")
        
        return "\n".join(context_parts) if context_parts else ""
    
    async def _call_llm_provider(
        self,
        message: str,
        system_prompt: str,
        conversation_context: str,
        provider: LLMProvider,
        conversation_type: ConversationType
    ) -> LLMResponse:
        """Call the specified LLM provider."""
        provider_config = self.llm_config["providers"].get(provider.value, {})
        
        if provider == LLMProvider.OPENAI:
            return await self._call_openai(message, system_prompt, conversation_context, provider_config)
        elif provider == LLMProvider.ANTHROPIC:
            return await self._call_anthropic(message, system_prompt, conversation_context, provider_config)
        elif provider == LLMProvider.GOOGLE:
            return await self._call_google(message, system_prompt, conversation_context, provider_config)
        elif provider == LLMProvider.LOCAL:
            return await self._call_local(message, system_prompt, conversation_context, provider_config)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    async def _call_openai(
        self,
        message: str,
        system_prompt: str,
        conversation_context: str,
        config: Dict[str, Any]
    ) -> LLMResponse:
        """Call OpenAI API."""
        try:
            import openai
            
            # Set API key
            if config.get("api_key"):
                openai.api_key = config["api_key"]
            elif not hasattr(openai, 'api_key') or not openai.api_key:
                # Try to get from environment
                import os
                openai.api_key = os.getenv("OPENAI_API_KEY")
            
            if not openai.api_key:
                raise ValueError("OpenAI API key not found. Set OPENAI_API_KEY environment variable or configure in llm_config.json")
            
            # Build messages
            messages = [
                {"role": "system", "content": system_prompt}
            ]
            
            if conversation_context:
                messages.append({"role": "system", "content": f"Context: {conversation_context}"})
            
            messages.append({"role": "user", "content": message})
            
            # Call API
            response = await openai.ChatCompletion.acreate(
                model=config.get("model", "gpt-4"),
                messages=messages,
                max_tokens=config.get("max_tokens", 2000),
                temperature=config.get("temperature", 0.7)
            )
            
            return LLMResponse(
                content=response.choices[0].message.content,
                provider=LLMProvider.OPENAI,
                model=config.get("model", "gpt-4"),
                conversation_type=ConversationType.GENERAL_QUERY,  # Will be set by caller
                user_id=None,  # Will be set by caller
                timestamp=datetime.now(),
                tokens_used=response.usage.total_tokens if hasattr(response, 'usage') else None,
                cost=self._calculate_openai_cost(response) if hasattr(response, 'usage') else None,
                confidence=0.9  # Default confidence for OpenAI
            )
            
        except ImportError:
            raise ImportError("OpenAI library not installed. Run: pip install openai")
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    async def _call_anthropic(
        self,
        message: str,
        system_prompt: str,
        conversation_context: str,
        config: Dict[str, Any]
    ) -> LLMResponse:
        """Call Anthropic API."""
        try:
            import anthropic
            
            # Set API key
            api_key = config.get("api_key") or os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("Anthropic API key not found. Set ANTHROPIC_API_KEY environment variable or configure in llm_config.json")
            
            client = anthropic.AsyncAnthropic(api_key=api_key)
            
            # Build prompt
            prompt = f"{system_prompt}\n\n{conversation_context}\n\nHuman: {message}\n\nAssistant:"
            
            # Call API
            response = await client.messages.create(
                model=config.get("model", "claude-3-sonnet-20240229"),
                max_tokens=config.get("max_tokens", 2000),
                temperature=config.get("temperature", 0.7),
                messages=[{"role": "user", "content": prompt}]
            )
            
            return LLMResponse(
                content=response.content[0].text,
                provider=LLMProvider.ANTHROPIC,
                model=config.get("model", "claude-3-sonnet-20240229"),
                conversation_type=ConversationType.GENERAL_QUERY,
                user_id=None,
                timestamp=datetime.now(),
                tokens_used=response.usage.input_tokens + response.usage.output_tokens if hasattr(response, 'usage') else None,
                confidence=0.9
            )
            
        except ImportError:
            raise ImportError("Anthropic library not installed. Run: pip install anthropic")
        except Exception as e:
            raise Exception(f"Anthropic API error: {str(e)}")
    
    async def _call_google(
        self,
        message: str,
        system_prompt: str,
        conversation_context: str,
        config: Dict[str, Any]
    ) -> LLMResponse:
        """Call Google Gemini API."""
        try:
            import google.generativeai as genai
            
            # Set API key
            api_key = config.get("api_key") or os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ValueError("Google API key not found. Set GOOGLE_API_KEY environment variable or configure in llm_config.json")
            
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(config.get("model", "gemini-pro"))
            
            # Build prompt
            prompt = f"{system_prompt}\n\n{conversation_context}\n\nUser: {message}"
            
            # Call API
            response = await model.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=config.get("max_tokens", 2000),
                    temperature=config.get("temperature", 0.7)
                )
            )
            
            return LLMResponse(
                content=response.text,
                provider=LLMProvider.GOOGLE,
                model=config.get("model", "gemini-pro"),
                conversation_type=ConversationType.GENERAL_QUERY,
                user_id=None,
                timestamp=datetime.now(),
                confidence=0.8
            )
            
        except ImportError:
            raise ImportError("Google Generative AI library not installed. Run: pip install google-generativeai")
        except Exception as e:
            raise Exception(f"Google API error: {str(e)}")
    
    async def _call_local(
        self,
        message: str,
        system_prompt: str,
        conversation_context: str,
        config: Dict[str, Any]
    ) -> LLMResponse:
        """Call local LLM (e.g., Ollama)."""
        try:
            import aiohttp
            
            base_url = config.get("base_url", "http://localhost:11434")
            model = config.get("model", "llama2")
            
            # Build prompt
            prompt = f"{system_prompt}\n\n{conversation_context}\n\nUser: {message}\n\nAssistant:"
            
            # Call local API
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{base_url}/api/generate",
                    json={
                        "model": model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": config.get("temperature", 0.7),
                            "num_predict": config.get("max_tokens", 2000)
                        }
                    }
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        return LLMResponse(
                            content=result.get("response", ""),
                            provider=LLMProvider.LOCAL,
                            model=model,
                            conversation_type=ConversationType.GENERAL_QUERY,
                            user_id=None,
                            timestamp=datetime.now(),
                            confidence=0.7
                        )
                    else:
                        raise Exception(f"Local LLM API error: {response.status}")
            
        except ImportError:
            raise ImportError("aiohttp library not installed. Run: pip install aiohttp")
        except Exception as e:
            raise Exception(f"Local LLM error: {str(e)}")
    
    def _calculate_openai_cost(self, response) -> Optional[float]:
        """Calculate cost for OpenAI API call."""
        if not hasattr(response, 'usage'):
            return None
        
        # Rough cost calculation (prices may vary)
        model = response.model
        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens
        
        if "gpt-4" in model:
            input_cost = input_tokens * 0.00003  # $0.03 per 1K tokens
            output_cost = output_tokens * 0.00006  # $0.06 per 1K tokens
        elif "gpt-3.5" in model:
            input_cost = input_tokens * 0.0000015  # $0.0015 per 1K tokens
            output_cost = output_tokens * 0.000002  # $0.002 per 1K tokens
        else:
            return None
        
        return input_cost + output_cost
    
    def _store_response(self, response: LLMResponse, user_id: Optional[str]) -> None:
        """Store LLM response in conversation history."""
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
        
        self.conversation_history[user_id].append(response)
        
        # Keep only last 50 responses per user
        if len(self.conversation_history[user_id]) > 50:
            self.conversation_history[user_id] = self.conversation_history[user_id][-50:]
    
    def get_conversation_history(self, user_id: str) -> List[LLMResponse]:
        """Get conversation history for a user."""
        return self.conversation_history.get(user_id, [])
    
    def analyze_sentiment(self, text: str, user_id: Optional[str] = None) -> LLMResponse:
        """Analyze sentiment of text using LLM."""
        prompt = f"Analyze the sentiment and emotional tone of the following text. Provide insights on the person's emotional state, concerns, and confidence level:\n\n{text}"
        
        # This would be called asynchronously in a real implementation
        # For now, return a mock response
        return LLMResponse(
            content="Sentiment analysis would be performed here using LLM.",
            provider=LLMProvider.OPENAI,
            model="gpt-4",
            conversation_type=ConversationType.SENTIMENT_ANALYSIS,
            user_id=user_id,
            timestamp=datetime.now(),
            confidence=0.9
        )
    
    def generate_investment_advice(
        self,
        user_profile: Dict[str, Any],
        market_context: Dict[str, Any],
        user_id: Optional[str] = None
    ) -> LLMResponse:
        """Generate investment advice using LLM."""
        prompt = f"""
        Based on the following user profile and market context, provide personalized investment advice:
        
        User Profile: {json.dumps(user_profile, indent=2)}
        Market Context: {json.dumps(market_context, indent=2)}
        
        Please provide specific, actionable investment recommendations considering the user's risk tolerance, goals, and current market conditions.
        """
        
        # This would be called asynchronously in a real implementation
        return LLMResponse(
            content="Investment advice would be generated here using LLM.",
            provider=LLMProvider.OPENAI,
            model="gpt-4",
            conversation_type=ConversationType.INVESTMENT_ADVICE,
            user_id=user_id,
            timestamp=datetime.now(),
            confidence=0.9
        )
    
    def update_llm_config(self, config: Dict[str, Any]) -> None:
        """Update LLM configuration."""
        self.llm_config.update(config)
        
        # Save to file
        config_file = Path("config/llm_config.json")
        try:
            with open(config_file, 'w') as f:
                json.dump(self.llm_config, f, indent=2)
        except IOError as e:
            print(f"Error saving LLM config: {e}")
    
    def get_available_providers(self) -> List[str]:
        """Get list of available LLM providers."""
        return list(self.llm_config["providers"].keys())
    
    def get_provider_config(self, provider: str) -> Dict[str, Any]:
        """Get configuration for a specific provider."""
        return self.llm_config["providers"].get(provider, {})

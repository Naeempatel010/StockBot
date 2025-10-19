# 🤖 LLM Integration Guide

## Overview

The Stock Agent system now includes comprehensive LLM (Large Language Model) integration, allowing you to connect various AI providers for natural language processing, conversation management, and intelligent analysis.

## 🏗️ Architecture

### LLM Integration Architecture

```mermaid
graph TB
    subgraph "User Interface"
        CLI[CLI Interface]
        MCP[MCP Servers]
        API[External APIs]
    end
    
    subgraph "LLM Agent Layer"
        LA[LLMAgent<br/>🧠 Natural Language Processing]
    end
    
    subgraph "LLM Providers"
        OAI[OpenAI<br/>GPT-4, GPT-3.5]
        ANT[Anthropic<br/>Claude-3]
        GOO[Google<br/>Gemini Pro]
        LOC[Local LLM<br/>Ollama, Llama2]
        AZU[Azure OpenAI<br/>Enterprise GPT]
    end
    
    subgraph "Agent Coordination"
        AC[AgentCoordinator<br/>🔄 Communication Hub]
        MB[MemoryBank<br/>💾 Context Storage]
    end
    
    subgraph "Existing Agents"
        UA[UserAgent]
        SA[SentimentAgent]
        MA[MasterAgent]
        QC[QualityController]
    end
    
    CLI --> LA
    MCP --> LA
    API --> LA
    
    LA --> OAI
    LA --> ANT
    LA --> GOO
    LA --> LOC
    LA --> AZU
    
    LA --> AC
    AC --> MB
    AC --> UA
    AC --> SA
    AC --> MA
    AC --> QC
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install LLM provider libraries
pip install openai anthropic google-generativeai aiohttp

# Or install all dependencies
pip install -r config/requirements.txt
```

### 2. Configure API Keys

#### Option A: Environment Variables (Recommended)
```bash
# Set your API keys as environment variables
export OPENAI_API_KEY="your-openai-api-key"
export ANTHROPIC_API_KEY="your-anthropic-api-key"
export GOOGLE_API_KEY="your-google-api-key"
```

#### Option B: Configuration File
Edit `config/llm_config.json`:
```json
{
  "providers": {
    "openai": {
      "api_key": "your-openai-api-key",
      "model": "gpt-4"
    },
    "anthropic": {
      "api_key": "your-anthropic-api-key",
      "model": "claude-3-sonnet-20240229"
    }
  }
}
```

### 3. Test LLM Connection

```bash
# Test OpenAI connection
python mcp_servers/llm_agent_mcp.py test_llm_connection --provider openai

# Test Anthropic connection
python mcp_servers/llm_agent_mcp.py test_llm_connection --provider anthropic
```

## 🔧 Configuration

### LLM Configuration File

The `config/llm_config.json` file contains all LLM settings:

```json
{
  "default_provider": "openai",
  "providers": {
    "openai": {
      "api_key": null,
      "model": "gpt-4",
      "max_tokens": 2000,
      "temperature": 0.7
    },
    "anthropic": {
      "api_key": null,
      "model": "claude-3-sonnet-20240229",
      "max_tokens": 2000,
      "temperature": 0.7
    },
    "google": {
      "api_key": null,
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
    "portfolio_analysis": "You are a professional financial advisor...",
    "investment_advice": "You are an expert investment advisor...",
    "sentiment_analysis": "You are a behavioral finance expert...",
    "risk_assessment": "You are a risk management specialist...",
    "general_query": "You are a helpful financial assistant...",
    "system_interaction": "You are an AI assistant for a stock portfolio management system..."
  }
}
```

### Supported Providers

| Provider | Models | API Key Required | Cost |
|----------|--------|------------------|------|
| **OpenAI** | GPT-4, GPT-3.5-turbo | ✅ | Pay-per-token |
| **Anthropic** | Claude-3 Sonnet, Haiku | ✅ | Pay-per-token |
| **Google** | Gemini Pro | ✅ | Pay-per-token |
| **Azure OpenAI** | GPT-4, GPT-3.5 | ✅ | Pay-per-token |
| **Local (Ollama)** | Llama2, Mistral, etc. | ❌ | Free |

## 💬 Usage Examples

### 1. Basic Chat

```python
from agents.llm_agent import LLMAgent, ConversationType, LLMProvider

# Create LLM agent
llm_agent = LLMAgent()

# Basic chat
response = await llm_agent.chat(
    message="What should I know about portfolio diversification?",
    conversation_type=ConversationType.INVESTMENT_ADVICE,
    provider=LLMProvider.OPENAI
)

print(response.content)
```

### 2. Portfolio Analysis

```python
# Portfolio analysis with context
response = await llm_agent.chat(
    message="Analyze my portfolio and suggest improvements",
    user_id="user123",
    conversation_type=ConversationType.PORTFOLIO_ANALYSIS,
    context={
        "portfolio_value": 100000,
        "risk_tolerance": "moderate",
        "investment_goals": ["retirement", "wealth_building"]
    }
)
```

### 3. Sentiment Analysis

```python
# Analyze user sentiment
response = llm_agent.analyze_sentiment(
    text="I'm worried about the market volatility and considering selling my stocks",
    user_id="user123"
)
```

### 4. Investment Advice

```python
# Generate personalized investment advice
response = llm_agent.generate_investment_advice(
    user_profile={
        "age": 35,
        "risk_tolerance": "moderate",
        "investment_goals": ["retirement"],
        "time_horizon": 25
    },
    market_context={
        "market_condition": "volatile",
        "interest_rates": "rising",
        "inflation": "moderate"
    },
    user_id="user123"
)
```

## 🔌 MCP Server Integration

### Available Tools

| Tool | Description | Parameters |
|------|-------------|------------|
| `chat` | Chat with LLM | message, user_id, conversation_type, provider, context |
| `analyze_sentiment` | Analyze text sentiment | text, user_id |
| `generate_investment_advice` | Generate investment advice | user_profile, market_context, user_id |
| `get_conversation_history` | Get chat history | user_id, limit |
| `update_llm_config` | Update LLM configuration | config |
| `get_available_providers` | List available providers | - |
| `get_provider_config` | Get provider configuration | provider |
| `test_llm_connection` | Test provider connection | provider |

### MCP Usage Examples

```bash
# Chat with LLM
python mcp_servers/llm_agent_mcp.py chat \
  --message "What are the benefits of index funds?" \
  --conversation_type investment_advice \
  --provider openai

# Analyze sentiment
python mcp_servers/llm_agent_mcp.py analyze_sentiment \
  --text "I'm excited about my new investment strategy" \
  --user_id user123

# Test connection
python mcp_servers/llm_agent_mcp.py test_llm_connection \
  --provider openai
```

## 🧠 Conversation Types

### 1. Portfolio Analysis
- **Purpose**: Analyze portfolio performance and suggest improvements
- **Context**: User profile, portfolio data, market conditions
- **Output**: Detailed analysis with specific recommendations

### 2. Investment Advice
- **Purpose**: Provide personalized investment recommendations
- **Context**: User goals, risk tolerance, market outlook
- **Output**: Actionable investment advice

### 3. Sentiment Analysis
- **Purpose**: Analyze user emotions and investment psychology
- **Context**: User text, previous sentiment data
- **Output**: Sentiment insights and behavioral recommendations

### 4. Risk Assessment
- **Purpose**: Evaluate and explain investment risks
- **Context**: Portfolio composition, market conditions
- **Output**: Risk analysis with mitigation strategies

### 5. General Query
- **Purpose**: Answer general financial questions
- **Context**: User question, basic profile
- **Output**: Informative responses

### 6. System Interaction
- **Purpose**: Help users navigate the system
- **Context**: System state, user actions
- **Output**: System guidance and help

## 🔄 Integration with Existing Agents

### UserAgent Integration
```python
# LLM can access user profile data
user_context = memory_bank.get_user_context(user_id)
llm_response = await llm_agent.chat(
    message="Based on my profile, what should I invest in?",
    user_id=user_id,
    context=user_context
)
```

### SentimentAgent Integration
```python
# LLM can analyze sentiment data
sentiment_data = sentiment_agent.get_latest_sentiment(user_id)
llm_response = await llm_agent.chat(
    message="Analyze my current sentiment and provide insights",
    user_id=user_id,
    conversation_type=ConversationType.SENTIMENT_ANALYSIS,
    context={"sentiment_data": sentiment_data.dict()}
)
```

### MasterAgent Integration
```python
# LLM can provide analysis insights
analysis = master_agent.generate_basic_portfolio_analysis(user_id)
llm_response = await llm_agent.chat(
    message="Explain my portfolio analysis in simple terms",
    user_id=user_id,
    conversation_type=ConversationType.PORTFOLIO_ANALYSIS,
    context={"analysis": analysis}
)
```

## 💰 Cost Management

### Cost Tracking
The system tracks costs for each LLM provider:

```python
# Get cost information from response
response = await llm_agent.chat(message="Hello", provider=LLMProvider.OPENAI)
print(f"Tokens used: {response.tokens_used}")
print(f"Cost: ${response.cost}")
```

### Cost Limits
Configure daily and monthly limits in `llm_config.json`:

```json
{
  "cost_tracking": {
    "enabled": true,
    "daily_limit": 10.0,
    "monthly_limit": 100.0,
    "alert_threshold": 0.8
  }
}
```

## 🔒 Security Best Practices

### 1. API Key Management
- Use environment variables for API keys
- Never commit API keys to version control
- Rotate API keys regularly
- Use different keys for different environments

### 2. Content Filtering
```json
{
  "quality_settings": {
    "content_filtering": true,
    "fact_checking": true,
    "source_attribution": true
  }
}
```

### 3. Rate Limiting
- Implement rate limiting for API calls
- Use exponential backoff for retries
- Monitor API usage and costs

## 🧪 Testing

### Test LLM Integration
```bash
# Run LLM integration tests
python tests/test_llm_integration.py

# Test specific provider
python mcp_servers/llm_agent_mcp.py test_llm_connection --provider openai
```

### Test Conversation Types
```python
# Test different conversation types
conversation_types = [
    ConversationType.PORTFOLIO_ANALYSIS,
    ConversationType.INVESTMENT_ADVICE,
    ConversationType.SENTIMENT_ANALYSIS,
    ConversationType.RISK_ASSESSMENT
]

for conv_type in conversation_types:
    response = await llm_agent.chat(
        message="Test message",
        conversation_type=conv_type
    )
    print(f"{conv_type.value}: {response.content[:100]}...")
```

## 🚀 Advanced Features

### 1. Custom System Prompts
```python
# Update system prompts
llm_agent.update_llm_config({
    "system_prompts": {
        "custom_analysis": "You are a specialized financial analyst focusing on ESG investments..."
    }
})
```

### 2. Conversation History
```python
# Get conversation history
history = llm_agent.get_conversation_history("user123")
for response in history:
    print(f"{response.timestamp}: {response.content[:100]}...")
```

### 3. Multi-Provider Fallback
```python
# Try multiple providers
providers = [LLMProvider.OPENAI, LLMProvider.ANTHROPIC, LLMProvider.GOOGLE]

for provider in providers:
    try:
        response = await llm_agent.chat(
            message="Hello",
            provider=provider
        )
        break
    except Exception as e:
        print(f"Provider {provider} failed: {e}")
        continue
```

## 🔮 Future Enhancements

### Planned Features
- **Multi-Modal Support**: Image and document analysis
- **Voice Integration**: Speech-to-text and text-to-speech
- **Real-time Streaming**: Streaming responses for better UX
- **Custom Models**: Fine-tuned models for financial analysis
- **Advanced Caching**: Intelligent response caching
- **A/B Testing**: Compare different LLM providers

### Integration Opportunities
- **Trading Platforms**: Real-time market analysis
- **News APIs**: Current market news integration
- **Social Media**: Sentiment analysis from social platforms
- **Research APIs**: Academic and financial research integration

## 📞 Support

### Troubleshooting

#### Common Issues
1. **API Key Not Found**: Set environment variables or update config
2. **Rate Limit Exceeded**: Implement backoff and retry logic
3. **Model Not Available**: Check model availability and permissions
4. **High Costs**: Set cost limits and monitor usage

#### Debug Mode
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Enable detailed logging for LLM operations
```

### Getting Help
- **Documentation**: See this guide and other docs
- **Issues**: Create GitHub issues for bugs
- **Discussions**: Use GitHub discussions for questions
- **Examples**: Check the examples directory

---

**🤖 LLM Integration** - *Bringing AI-powered natural language processing to your Stock Agent system*

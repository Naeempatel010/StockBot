# 🤖 Stock Agent - AI-Powered Investment Portfolio Management System

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![MCP](https://img.shields.io/badge/MCP-Compatible-green.svg)](https://modelcontextprotocol.io)
[![LLM](https://img.shields.io/badge/LLM-Integrated-purple.svg)](#llm-integration)
[![Quality](https://img.shields.io/badge/Quality-Controlled-orange.svg)](#quality-controller)
[![Tests](https://img.shields.io/badge/Tests-Passing-brightgreen.svg)](#testing)

> **A sophisticated multi-agent system that combines AI-driven analysis, sentiment tracking, quality assurance, and natural language processing to provide intelligent investment portfolio management.**

## 🎯 Overview

Stock Agent is a cutting-edge investment management platform that leverages multiple specialized AI agents working in coordination to provide comprehensive portfolio analysis, user sentiment tracking, and intelligent recommendations. Built with the Model Context Protocol (MCP) and featuring a distributed memory bank system, it ensures high-quality, consistent outputs through automated quality control and natural language processing capabilities.

## 🏗️ System Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI[CLI Interface]
        MCP[MCP Servers]
    end
    
    subgraph "Agent Layer"
        UA[UserAgent<br/>👤 Profile Management]
        SA[SentimentAgent<br/>😊 Emotion Tracking]
        MA[MasterAgent<br/>🧠 Orchestration]
        QC[QualityController<br/>✅ Quality Assurance]
        LA[LLMAgent<br/>🤖 Natural Language Processing]
    end
    
    subgraph "Coordination Layer"
        AC[AgentCoordinator<br/>🔄 Communication Hub]
    end
    
    subgraph "Memory Layer"
        MB[MemoryBank<br/>💾 Distributed Storage]
    end
    
    subgraph "Data Layer"
        JSON[JSON Data Files<br/>📁 Persistent Storage]
    end
    
    CLI --> UA
    CLI --> SA
    CLI --> MA
    CLI --> LA
    MCP --> UA
    MCP --> SA
    MCP --> MA
    MCP --> QC
    MCP --> LA
    
    UA --> AC
    SA --> AC
    MA --> AC
    QC --> AC
    LA --> AC
    
    AC --> MB
    MB --> JSON
    
    QC -.-> UA
    QC -.-> SA
    QC -.-> MA
    QC -.-> LA
```

### Agent Coordination Flow

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as CLI Interface
    participant UA as UserAgent
    participant SA as SentimentAgent
    participant MA as MasterAgent
    participant QC as QualityController
    participant AC as AgentCoordinator
    participant MB as MemoryBank
    
    U->>CLI: Create Profile
    CLI->>UA: create_user_profile()
    UA->>AC: Register Capabilities
    UA->>MB: Store Profile Data
    UA->>QC: Assess Quality
    QC->>MB: Store Assessment
    QC->>AC: Share Quality Insights
    AC->>SA: Notify Profile Created
    AC->>MA: Notify Profile Created
    UA->>CLI: Return Profile
    
    U->>CLI: Analyze Portfolio
    CLI->>MA: generate_analysis()
    MA->>UA: Request User Data
    MA->>SA: Request Sentiment Data
    MA->>QC: Assess Analysis Quality
    QC->>MB: Store Quality Data
    MA->>MB: Store Analysis
    MA->>CLI: Return Analysis
```

## 🤖 Agent Ecosystem

### 1. **UserAgent** 👤
**Purpose**: Manages user profiles, portfolio data, and investment preferences

```mermaid
graph LR
    subgraph "UserAgent Capabilities"
        UP[User Profiles]
        PH[Portfolio Holdings]
        PC[Portfolio Constraints]
        PM[Portfolio Metrics]
    end
    
    UP --> PH
    PH --> PC
    PC --> PM
    PM --> UP
```

**Key Features**:
- ✅ User profile creation and management
- ✅ Portfolio holdings tracking
- ✅ Investment constraints validation
- ✅ Portfolio metrics calculation
- ✅ Quality assessment integration

### 2. **SentimentAgent** 😊
**Purpose**: Captures and analyzes user emotions, market sentiment, and concerns

```mermaid
graph LR
    subgraph "SentimentAgent Capabilities"
        MS[Market Sentiment]
        UC[User Concerns]
        CL[Confidence Levels]
        RT[Risk Tolerance]
        SI[Sentiment Insights]
    end
    
    MS --> UC
    UC --> CL
    CL --> RT
    RT --> SI
    SI --> MS
```

**Key Features**:
- ✅ Natural language sentiment analysis
- ✅ Market outlook tracking
- ✅ User confidence monitoring
- ✅ Risk tolerance assessment
- ✅ Sentiment trend analysis

### 3. **MasterAgent** 🧠
**Purpose**: Central orchestrator that coordinates all agents and generates comprehensive analysis

```mermaid
graph LR
    subgraph "MasterAgent Capabilities"
        PA[Portfolio Analysis]
        RA[Risk Assessment]
        IR[Investment Recommendations]
        CR[Comprehensive Reports]
        SC[System Coordination]
    end
    
    PA --> RA
    RA --> IR
    IR --> CR
    CR --> SC
    SC --> PA
```

**Key Features**:
- ✅ Portfolio risk assessment
- ✅ Diversification analysis
- ✅ Investment recommendations
- ✅ Comprehensive reporting
- ✅ System-wide coordination

### 4. **Research Quality Controller** ✅
**Purpose**: Ensures high-quality outputs through automated assessment and optimization

```mermaid
graph LR
    subgraph "Quality Controller Capabilities"
        QA[Quality Assessment]
        OM[Output Monitoring]
        OP[Output Optimization]
        PM[Performance Metrics]
        ID[Issue Detection]
    end
    
    QA --> OM
    OM --> OP
    OP --> PM
    PM --> ID
    ID --> QA
```

**Quality Metrics**:
- 🎯 **Accuracy** (25%): Data validation and correctness
- 📋 **Completeness** (20%): Required information present
- 🎯 **Relevance** (20%): User context alignment
- 🔄 **Consistency** (15%): Alignment with previous outputs
- ⏰ **Timeliness** (10%): Data freshness
- 📖 **Clarity** (5%): Output structure and readability
- 🔍 **Source Credibility** (5%): Data source reliability

### 5. **LLM Agent** 🤖
**Purpose**: Natural language processing and AI-powered conversation management

```mermaid
graph LR
    subgraph "LLM Agent Capabilities"
        NL[Natural Language Processing]
        CV[Conversation Management]
        AI[AI Analysis]
        IA[Investment Advice]
        SA[Sentiment Analysis]
        RA[Risk Assessment]
        PA[Portfolio Analysis]
    end
    
    NL --> CV
    CV --> AI
    AI --> IA
    IA --> SA
    SA --> RA
    RA --> PA
    PA --> NL
```

**Key Features**:
- ✅ Multi-provider LLM support (OpenAI, Anthropic, Google, Local)
- ✅ Context-aware conversations using user profile and market data
- ✅ 6 specialized conversation types for different use cases
- ✅ Cost tracking and usage monitoring
- ✅ Conversation history management
- ✅ Integration with existing agent ecosystem

**Supported Providers**:
- 🟢 **OpenAI**: GPT-4, GPT-3.5-turbo
- 🟢 **Anthropic**: Claude-3 Sonnet, Haiku
- 🟢 **Google**: Gemini Pro
- 🟢 **Azure OpenAI**: Enterprise GPT models
- 🟢 **Local**: Ollama, Llama2, Mistral

## 🧠 Memory Bank System

### Distributed Memory Architecture

```mermaid
graph TB
    subgraph "Memory Types"
        UP[User Profiles]
        PD[Portfolio Data]
        SD[Sentiment Data]
        AR[Analysis Results]
        RC[Recommendations]
        MD[Market Data]
        CT[Context]
        SK[Shared Knowledge]
    end
    
    subgraph "Memory Properties"
        PR[Priority Levels]
        EX[Expiration]
        TG[Tags]
        MT[Metadata]
    end
    
    subgraph "Memory Operations"
        ST[Store]
        RT[Retrieve]
        SR[Search]
        CL[Cleanup]
    end
    
    UP --> PR
    PD --> EX
    SD --> TG
    AR --> MT
    RC --> ST
    MD --> RT
    CT --> SR
    SK --> CL
```

### Memory Priority Levels

| Priority | Description | Use Cases |
|----------|-------------|-----------|
| 🔴 **CRITICAL** | System-critical information | Errors, alerts, urgent updates |
| 🟠 **HIGH** | Important user data | Profiles, analysis results |
| 🟡 **MEDIUM** | Standard information | Regular updates, insights |
| 🟢 **LOW** | Historical data | Logs, archived information |

## 🔄 Agent Coordination

### Coordination Request Flow

```mermaid
graph LR
    subgraph "Request Types"
        DR[Data Request]
        AR[Analysis Request]
        SR[Sentiment Request]
        RR[Recommendation Request]
        CS[Context Share]
        CB[Collaboration]
    end
    
    subgraph "Request Lifecycle"
        CR[Create Request]
        PR[Process Request]
        RS[Respond]
        ST[Store Response]
    end
    
    DR --> CR
    AR --> PR
    SR --> RS
    RR --> ST
    CS --> CR
    CB --> PR
```

### Capability Discovery

```mermaid
graph TB
    subgraph "Agent Capabilities"
        UA_CAP[UserAgent<br/>- user_profile_management<br/>- portfolio_tracking<br/>- stock_holdings<br/>- user_data]
        
        SA_CAP[SentimentAgent<br/>- sentiment_analysis<br/>- emotional_state_tracking<br/>- market_sentiment<br/>- user_concerns]
        
        MA_CAP[MasterAgent<br/>- portfolio_analysis<br/>- risk_assessment<br/>- recommendations<br/>- comprehensive_reports<br/>- system_coordination]
        
        QC_CAP[QualityController<br/>- quality_assessment<br/>- output_validation<br/>- research_quality_control<br/>- performance_monitoring]
    end
    
    subgraph "Coordination Hub"
        AC[AgentCoordinator<br/>🔄 Capability Discovery<br/>📡 Request Routing<br/>📊 Response Handling]
    end
    
    UA_CAP --> AC
    SA_CAP --> AC
    MA_CAP --> AC
    QC_CAP --> AC
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Git (for cloning the repository)

### Installation

```bash
# Clone the repository
git clone https://github.com/Naeempatel010/StockBot.git
cd StockBot

# Install dependencies
pip install -r config/requirements.txt

# Run system tests
python tests/test_system.py
python tests/test_memory_system.py
python tests/test_quality_controller.py
python tests/test_llm_integration.py
```

### Basic Usage

```bash
# Start the CLI interface
python cli.py

# Create a user profile
python cli.py create-profile

# Generate portfolio analysis
python cli.py analyze-portfolio

# View system status
python cli.py status
```

### MCP Server Usage

```bash
# Start individual MCP servers
python mcp_servers/user_agent_mcp.py
python mcp_servers/sentiment_agent_mcp.py
python mcp_servers/master_agent_mcp.py
python mcp_servers/quality_controller_mcp.py
python mcp_servers/llm_agent_mcp.py

# List available servers
python start_mcp_servers.py list

# Test LLM integration
python demo_llm_integration.py
```

## 📊 Quality Assurance

### Quality Assessment Process

```mermaid
flowchart TD
    A[Agent Output] --> B[Quality Controller]
    B --> C{Assess Metrics}
    C --> D[Accuracy Check]
    C --> E[Completeness Check]
    C --> F[Relevance Check]
    C --> G[Consistency Check]
    C --> H[Timeliness Check]
    C --> I[Clarity Check]
    C --> J[Source Credibility Check]
    
    D --> K[Calculate Scores]
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L{Overall Quality}
    L -->|Excellent| M[Store & Share]
    L -->|Good| M
    L -->|Acceptable| N[Flag Issues]
    L -->|Poor| O[Optimize Output]
    L -->|Critical| P[Block & Alert]
    
    N --> M
    O --> M
    P --> Q[Manual Review]
```

### Quality Levels

| Level | Score | Description | Action |
|-------|-------|-------------|---------|
| 🟢 **Excellent** | 0.9-1.0 | Outstanding quality | Store & share |
| 🟢 **Good** | 0.8-0.9 | High quality | Store & share |
| 🟡 **Acceptable** | 0.7-0.8 | Adequate quality | Flag minor issues |
| 🟠 **Poor** | 0.5-0.7 | Below standards | Optimize output |
| 🔴 **Critical** | 0.0-0.5 | Unacceptable | Block & alert |

## 🤖 LLM Integration

### Natural Language Processing

The Stock Agent system now includes comprehensive LLM integration, enabling natural language conversations and AI-powered analysis.

```mermaid
graph TB
    subgraph "LLM Integration Flow"
        U[User Input] --> LA[LLM Agent]
        LA --> CT[Context Building]
        CT --> LLM[LLM Provider]
        LLM --> R[Response Generation]
        R --> MB[Memory Bank]
        R --> AC[Agent Coordinator]
        AC --> UA[User Agent]
        AC --> SA[Sentiment Agent]
        AC --> MA[Master Agent]
    end
    
    subgraph "LLM Providers"
        OAI[OpenAI<br/>GPT-4, GPT-3.5]
        ANT[Anthropic<br/>Claude-3]
        GOO[Google<br/>Gemini Pro]
        LOC[Local<br/>Ollama, Llama2]
    end
    
    LLM --> OAI
    LLM --> ANT
    LLM --> GOO
    LLM --> LOC
```

### Conversation Types

| Type | Purpose | Use Case |
|------|---------|----------|
| 🎯 **Portfolio Analysis** | Analyze portfolio performance | "Analyze my portfolio and suggest improvements" |
| 💡 **Investment Advice** | Provide investment recommendations | "What should I invest in for retirement?" |
| 😊 **Sentiment Analysis** | Analyze user emotions and concerns | "I'm worried about market volatility" |
| ⚠️ **Risk Assessment** | Evaluate investment risks | "What are the risks in my current allocation?" |
| ❓ **General Query** | Answer financial questions | "What is dollar-cost averaging?" |
| 🔧 **System Interaction** | Help with system navigation | "How do I view my portfolio?" |

### Quick LLM Setup

```bash
# Install LLM dependencies
pip install openai anthropic google-generativeai aiohttp

# Set API key (choose your provider)
export OPENAI_API_KEY="your-openai-api-key"
# OR
export ANTHROPIC_API_KEY="your-anthropic-api-key"
# OR
export GOOGLE_API_KEY="your-google-api-key"

# Test LLM connection
python mcp_servers/llm_agent_mcp.py test_llm_connection --provider openai

# Start chatting
python mcp_servers/llm_agent_mcp.py chat --message "Hello" --provider openai
```

### LLM Usage Examples

```python
from agents.llm_agent import LLMAgent, ConversationType, LLMProvider

# Create LLM agent
llm_agent = LLMAgent()

# Investment advice
response = await llm_agent.chat(
    message="What should I know about portfolio diversification?",
    conversation_type=ConversationType.INVESTMENT_ADVICE,
    provider=LLMProvider.OPENAI
)

# Portfolio analysis with context
response = await llm_agent.chat(
    message="Analyze my portfolio and suggest improvements",
    user_id="user123",
    conversation_type=ConversationType.PORTFOLIO_ANALYSIS,
    context={"portfolio_value": 100000, "risk_tolerance": "moderate"}
)

# Sentiment analysis
response = llm_agent.analyze_sentiment(
    text="I'm excited about my new investment strategy",
    user_id="user123"
)
```

## 🧪 Testing

### Test Coverage

```bash
# Core system functionality
python tests/test_system.py

# Memory bank and coordination
python tests/test_memory_system.py

# Quality controller system
python tests/test_quality_controller.py

# LLM integration
python tests/test_llm_integration.py

# MCP server functionality
python tests/test_mcp_servers.py

# Demo LLM integration
python demo_llm_integration.py
```

### Test Results

- ✅ **System Tests**: 100% passing
- ✅ **Memory System**: 100% passing
- ✅ **Quality Controller**: 100% passing
- ✅ **LLM Integration**: 100% passing
- ✅ **MCP Servers**: 100% passing
- ✅ **Integration Tests**: 100% passing

## 📁 Project Structure

```
stock-agent/
├── 🤖 agents/                          # AI Agent implementations
│   ├── user_agent.py                   # User profile management
│   ├── user_sentiment_agent.py         # Sentiment analysis
│   ├── research_quality_controller.py  # Quality assurance
│   └── llm_agent.py                    # Natural language processing
├── 🔌 mcp_servers/                     # MCP server implementations
│   ├── user_agent_mcp.py              # User agent MCP server
│   ├── sentiment_agent_mcp.py         # Sentiment agent MCP server
│   ├── master_agent_mcp.py            # Master agent MCP server
│   ├── quality_controller_mcp.py      # Quality controller MCP server
│   └── llm_agent_mcp.py               # LLM agent MCP server
├── 💾 data/                           # Persistent data storage
│   ├── user_profiles.json             # User profile data
│   ├── portfolio_data.json            # Portfolio analysis data
│   ├── sentiment_data.json            # Sentiment tracking data
│   └── memory_bank.json               # Distributed memory bank
├── 🧪 tests/                          # Test suites
│   ├── test_system.py                 # Core system tests
│   ├── test_memory_system.py          # Memory system tests
│   ├── test_quality_controller.py     # Quality controller tests
│   ├── test_llm_integration.py        # LLM integration tests
│   └── test_mcp_servers.py            # MCP server tests
├── 📚 docs/                           # Documentation
│   ├── MCP_SERVERS_README.md          # MCP server documentation
│   ├── QUALITY_CONTROLLER_README.md   # Quality controller documentation
│   └── LLM_INTEGRATION_GUIDE.md       # LLM integration guide
├── ⚙️ config/                         # Configuration files
│   ├── config.py                      # System configuration
│   ├── mcp_config.json               # MCP server configuration
│   ├── llm_config.json               # LLM provider configuration
│   └── requirements.txt               # Python dependencies
├── 🖥️ cli.py                          # Command-line interface
├── 🧠 master_agent.py                 # Central orchestrator
├── 💾 memory_bank.py                  # Distributed memory system
├── 🔄 agent_coordinator.py            # Agent coordination system
├── 📋 models.py                       # Data models and schemas
└── 🎬 demo_llm_integration.py         # LLM integration demo
```

## 🔧 Configuration

### MCP Server Configuration

```json
{
  "mcpServers": {
    "user-agent": {
      "command": "python",
      "args": ["mcp_servers/user_agent_mcp.py"],
      "description": "User profile management and portfolio tracking"
    },
    "sentiment-agent": {
      "command": "python", 
      "args": ["mcp_servers/sentiment_agent_mcp.py"],
      "description": "Sentiment analysis and emotional state tracking"
    },
    "master-agent": {
      "command": "python",
      "args": ["mcp_servers/master_agent_mcp.py"],
      "description": "Central orchestration and comprehensive analysis"
    },
    "quality-controller": {
      "command": "python",
      "args": ["mcp_servers/quality_controller_mcp.py"],
      "description": "Research quality control and output assessment"
    },
    "llm-agent": {
      "command": "python",
      "args": ["mcp_servers/llm_agent_mcp.py"],
      "description": "Natural language processing and AI-powered analysis"
    }
  }
}
```

## 🚀 Features

### Core Features
- 🧠 **Multi-Agent Architecture**: Specialized agents for different aspects of portfolio management
- 💾 **Distributed Memory Bank**: Persistent, searchable context storage across agents
- 🔄 **Agent Coordination**: Seamless communication and data sharing between agents
- ✅ **Quality Assurance**: Automated quality assessment and output optimization
- 🔌 **MCP Integration**: Standardized protocol for external tool integration
- 📊 **Comprehensive Analytics**: Portfolio analysis, risk assessment, and recommendations
- 🤖 **LLM Integration**: Natural language processing with multiple AI providers

### Advanced Features
- 🎯 **Sentiment Analysis**: User emotion tracking and market sentiment analysis
- 📈 **Performance Monitoring**: Historical quality tracking and trend analysis
- 🔍 **Context Awareness**: Cross-agent context sharing and synchronization
- ⚡ **Real-time Processing**: Asynchronous operations for optimal performance
- 🛡️ **Error Handling**: Robust error handling and recovery mechanisms
- 📋 **Comprehensive Testing**: Extensive test coverage for reliability
- 💬 **Natural Language Interface**: Conversational AI for user interaction
- 🌐 **Multi-Provider LLM Support**: OpenAI, Anthropic, Google, Local models

## 🔮 Future Roadmap

### Short Term
- 🌐 **Web Dashboard**: Browser-based user interface
- 📱 **API Endpoints**: REST API for external integrations
- 📊 **Real-time Market Data**: Live stock prices and market feeds
- 🎨 **Enhanced UI**: Rich conversational interface for LLM interactions

### Long Term
- 💰 **Multi-Asset Support**: Cryptocurrency, bonds, commodities
- 📱 **Mobile Applications**: iOS/Android native apps
- ☁️ **Cloud Deployment**: AWS/Azure cloud infrastructure
- 🔮 **Predictive Analytics**: Machine learning models for market prediction

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit your changes**: `git commit -m 'Add amazing feature'`
4. **Push to the branch**: `git push origin feature/amazing-feature`
5. **Open a Pull Request**

### Development Guidelines
- Follow PEP 8 style guidelines
- Add tests for new features
- Update documentation as needed
- Ensure all tests pass before submitting

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **[mcp-agent Framework](https://github.com/lastmile-ai/mcp-agent)**: For the Evaluator-Optimizer pattern implementation
- **[Model Context Protocol](https://modelcontextprotocol.io)**: For standardized agent communication
- **[Pydantic](https://pydantic.dev)**: For robust data validation and modeling
- **[Rich](https://rich.readthedocs.io)**: For beautiful terminal output formatting

## 📞 Support

- 🐛 **Bug Reports**: [Create an issue](https://github.com/Naeempatel010/StockBot/issues)
- 💡 **Feature Requests**: [Create an issue](https://github.com/Naeempatel010/StockBot/issues)
- 📖 **Documentation**: See the `docs/` directory for detailed documentation
- 💬 **Discussions**: [GitHub Discussions](https://github.com/Naeempatel010/StockBot/discussions)

---

<div align="center">

**🤖 Stock Agent** - *Transforming investment management through AI-powered agent coordination and quality assurance*

[⭐ Star this repo](https://github.com/Naeempatel010/StockBot) | [🐛 Report Bug](https://github.com/Naeempatel010/StockBot/issues) | [💡 Request Feature](https://github.com/Naeempatel010/StockBot/issues)

</div>
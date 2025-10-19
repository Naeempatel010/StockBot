# 🤖 MCP Servers for Stock Agent System

This document describes the Model Context Protocol (MCP) servers implemented for the Stock Agent system. Each agent has been wrapped as an MCP server to enable external access and integration with MCP-compatible clients.

## 📋 Overview

The Stock Agent system now includes three MCP servers:

1. **UserAgent MCP Server** - User profile management and portfolio tracking
2. **SentimentAgent MCP Server** - Sentiment analysis and emotional state tracking  
3. **MasterAgent MCP Server** - Central orchestration and comprehensive analysis

## 🚀 Quick Start

### Installation

```bash
# Install MCP dependencies
pip install mcp

# Verify installation
python -c "import mcp; print('MCP installed successfully')"
```

### Running MCP Servers

```bash
# List available servers
python start_mcp_servers.py list

# Get server information
python start_mcp_servers.py info user-agent

# Start a specific server
python start_mcp_servers.py start user-agent

# Start all servers
python start_mcp_servers.py start-all

# Check server status
python start_mcp_servers.py status

# Stop servers
python start_mcp_servers.py stop-all
```

### Testing MCP Servers

```bash
# Run comprehensive demo
python demo_mcp_servers.py

# Test individual server functionality
python -c "from mcp_servers.user_agent_mcp import UserAgentMCPServer; print('UserAgent MCP server ready')"
```

## 🔧 Server Details

### 1. UserAgent MCP Server

**File**: `mcp_servers/user_agent_mcp.py`  
**Description**: Manages user profiles, stock holdings, and portfolio data

**Available Tools**:
- `create_user_profile` - Create new user profile with investment preferences
- `get_user_profile` - Retrieve user profile by ID
- `update_user_profile` - Update user profile with new data
- `add_stock_holding` - Add stock holding to user's portfolio
- `remove_stock_holding` - Remove stock holding from portfolio
- `get_portfolio_summary` - Get comprehensive portfolio summary with metrics
- `list_all_users` - Get list of all user IDs in the system
- `delete_user_profile` - Delete a user profile

**Example Usage**:
```python
# Create user profile
{
  "user_id": "user_001",
  "name": "John Doe",
  "age": 35,
  "income": 75000,
  "risk_level": "moderate",
  "experience_level": "intermediate",
  "investment_goals": ["retirement", "wealth_building"],
  "time_horizon_years": 20,
  "portfolio_value": 25000,
  "monthly_investment": 1000
}
```

### 2. SentimentAgent MCP Server

**File**: `mcp_servers/sentiment_agent_mcp.py`  
**Description**: Captures and analyzes user sentiment and emotional state

**Available Tools**:
- `capture_sentiment` - Capture user sentiment data with market outlook
- `capture_sentiment_from_text` - Extract sentiment from natural language text
- `get_sentiment_history` - Get sentiment history for a user
- `get_latest_sentiment` - Get the most recent sentiment for a user
- `get_sentiment_trend` - Analyze sentiment trend over time
- `generate_sentiment_insights` - Generate insights based on sentiment history
- `analyze_sentiment_keywords` - Analyze sentiment from keywords/phrases
- `get_sentiment_statistics` - Get statistical summary of sentiment data

**Example Usage**:
```python
# Capture sentiment from text
{
  "user_id": "user_001",
  "text_input": "I'm feeling optimistic about the tech sector. Recent earnings look strong."
}

# Get sentiment trend
{
  "user_id": "user_001",
  "days": 30
}
```

### 3. MasterAgent MCP Server

**File**: `mcp_servers/master_agent_mcp.py`  
**Description**: Central orchestration and comprehensive analysis

**Available Tools**:
- `create_user_profile` - Create user profile through master agent
- `generate_portfolio_analysis` - Generate comprehensive portfolio analysis
- `get_portfolio_summary` - Get portfolio summary with metrics
- `add_stock_holding` - Add stock holding to portfolio
- `remove_stock_holding` - Remove stock holding from portfolio
- `get_analysis_history` - Get analysis history for a user
- `get_recommendation_history` - Get recommendation history for a user
- `get_latest_recommendations` - Get latest recommendations for a user
- `get_system_status` - Get overall system status and statistics
- `list_all_users` - Get list of all user IDs
- `generate_comprehensive_report` - Generate comprehensive report combining all data

**Example Usage**:
```python
# Generate comprehensive report
{
  "user_id": "user_001",
  "include_sentiment": true,
  "include_recommendations": true
}

# Get system status
{}
```

## ⚙️ Configuration

### MCP Configuration File

The `mcp_config.json` file contains server configurations:

```json
{
  "mcpServers": {
    "user-agent": {
      "command": "python",
      "args": ["mcp_servers/user_agent_mcp.py"],
      "description": "User profile management and portfolio tracking",
      "capabilities": ["create_user_profile", "get_user_profile", ...]
    }
  },
  "serverSettings": {
    "timeout": 30,
    "maxRetries": 3,
    "logLevel": "INFO"
  }
}
```

### Environment Variables

```bash
# Optional: Set log level
export LOG_LEVEL=INFO

# Optional: Set data directory
export DATA_DIR=./data
```

## 🔌 Integration with MCP Clients

### Using with Claude Desktop

Add to your Claude Desktop configuration:

```json
{
  "mcpServers": {
    "stock-agent-user": {
      "command": "python",
      "args": ["path/to/stock-agent/mcp_servers/user_agent_mcp.py"]
    },
    "stock-agent-sentiment": {
      "command": "python", 
      "args": ["path/to/stock-agent/mcp_servers/sentiment_agent_mcp.py"]
    },
    "stock-agent-master": {
      "command": "python",
      "args": ["path/to/stock-agent/mcp_servers/master_agent_mcp.py"]
    }
  }
}
```

### Using with Other MCP Clients

The servers implement the standard MCP protocol and can be used with any MCP-compatible client:

```python
# Example client usage
import asyncio
from mcp.client import Client

async def use_stock_agent():
    client = Client("user-agent")
    await client.connect()
    
    # List available tools
    tools = await client.list_tools()
    
    # Call a tool
    result = await client.call_tool("create_user_profile", {
        "user_id": "test_user",
        "name": "Test User",
        # ... other parameters
    })
    
    print(result)
```

## 📊 Data Flow

```
MCP Client
    ↓
MCP Server (UserAgent/SentimentAgent/MasterAgent)
    ↓
Stock Agent Core (UserAgent/SentimentAgent/MasterAgent)
    ↓
Data Storage (JSON files)
```

## 🧪 Testing

### Automated Testing

```bash
# Run comprehensive demo
python demo_mcp_servers.py

# Expected output:
# UserAgent       MCP Server: PASSED
# SentimentAgent  MCP Server: PASSED  
# MasterAgent     MCP Server: PASSED
# Overall: 3/3 servers working correctly
```

### Manual Testing

```bash
# Test individual server
python mcp_servers/user_agent_mcp.py

# Test server manager
python start_mcp_servers.py status
```

## 🚨 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **Port Conflicts**: Each server runs on stdio, no port conflicts expected

3. **Data File Permissions**: Ensure write permissions for data directory
   ```bash
   chmod 755 data/
   ```

4. **Unicode Issues**: Use UTF-8 encoding for text input

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python start_mcp_servers.py start-all
```

## 🔮 Future Enhancements

### Planned Features

1. **HTTP Transport**: Add HTTP-based MCP servers for web integration
2. **Authentication**: Add authentication and authorization
3. **Rate Limiting**: Implement rate limiting for API calls
4. **Monitoring**: Add health checks and metrics
5. **Load Balancing**: Support for multiple server instances

### Integration Opportunities

1. **Claude Desktop**: Direct integration with Claude for AI assistance
2. **Web Applications**: HTTP-based MCP servers for web UIs
3. **Mobile Apps**: REST API wrappers around MCP servers
4. **Third-party Tools**: Integration with trading platforms and data providers

## 📚 API Reference

### Tool Schemas

Each tool follows the MCP Tool schema with:
- `name`: Tool identifier
- `description`: Human-readable description
- `inputSchema`: JSON Schema for input validation

### Response Format

All tools return `TextContent` objects with:
- `type`: "text"
- `text`: JSON-formatted response string

### Error Handling

Errors are returned as text content with error details:
```json
{
  "error": "Error message",
  "details": "Additional error information"
}
```

## 🎯 Use Cases

### 1. AI Assistant Integration
- Claude Desktop can access user portfolios
- Generate investment recommendations
- Analyze sentiment and market outlook

### 2. Web Application Backend
- REST API wrapper around MCP servers
- Real-time portfolio updates
- Sentiment dashboard

### 3. Trading Platform Integration
- Portfolio synchronization
- Risk assessment
- Automated rebalancing

### 4. Research and Analytics
- Bulk data analysis
- Sentiment trend analysis
- Portfolio optimization

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the demo output for expected behavior
3. Check server logs for error details
4. Ensure all dependencies are properly installed

---

**Note**: These MCP servers provide a standardized interface to the Stock Agent system, enabling integration with various MCP-compatible clients and tools. The servers maintain full compatibility with the existing Stock Agent functionality while adding external access capabilities.

# 📊 Stock Agent - AI-Driven Investment Portfolio Management

A modular agent-based system built in Python that helps users manage their investment portfolios through AI-driven analysis, recommendations, and sentiment tracking. The system is designed for long-term scalability and ease of deployment.

## 🚀 Features

- **User Profile Management**: Collect and manage structured user data (income, risk level, age, experience, stock breakdown, constraints)
- **Sentiment Analysis**: Capture user emotions and subjective goals using natural language processing
- **Portfolio Analysis**: Generate basic portfolio metrics, risk assessment, and diversification analysis
- **Recommendation Engine**: Provide actionable investment recommendations based on user profile and sentiment
- **CLI Interface**: Interactive command-line interface for easy user interaction and testing
- **Data Persistence**: JSON-based storage system for prototyping and development

## 🧱 Architecture

### Core Components

1. **UserAgent**: Collects and manages structured user profile data
2. **UserSentimentAgent**: Captures and analyzes user emotions and market sentiment
3. **MasterAgent**: Central orchestrator that coordinates between agents and manages data flow
4. **CLI Interface**: Interactive command-line interface for user interaction

### Data Models

- **UserProfile**: Complete user profile with investment preferences and constraints
- **UserSentiment**: User sentiment and emotional state data
- **StockHolding**: Individual stock holding in portfolio
- **PortfolioConstraints**: Investment constraints and preferences
- **AnalysisResult**: Base class for analysis results
- **Recommendation**: Investment recommendations with reasoning

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd stock-agent
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables** (optional):
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

## 🚀 Quick Start

### 1. Create a User Profile

```bash
python cli.py create-profile
```

Follow the interactive prompts to:
- Enter user information (name, age, income)
- Select risk level (conservative/moderate/aggressive)
- Choose experience level (beginner/intermediate/advanced)
- Set investment goals (retirement, wealth building, etc.)
- Add current stock holdings (optional)

### 2. View User Profile

```bash
python cli.py view-profile <user_id>
```

### 3. Add Stock Holdings

```bash
python cli.py add-holding <user_id>
```

### 4. Capture User Sentiment

```bash
python cli.py capture-sentiment <user_id>
```

### 5. Analyze Portfolio

```bash
python cli.py analyze-portfolio <user_id>
```

### 6. Get Sentiment Insights

```bash
python cli.py sentiment-insights <user_id>
```

## 📋 Available Commands

| Command | Description |
|---------|-------------|
| `create-profile` | Create a new user profile |
| `view-profile <user_id>` | View user profile and portfolio summary |
| `add-holding <user_id>` | Add a stock holding to user's portfolio |
| `capture-sentiment <user_id>` | Capture user sentiment and market outlook |
| `analyze-portfolio <user_id>` | Generate portfolio analysis |
| `sentiment-insights <user_id>` | Get sentiment insights and trends |
| `list-users` | List all users in the system |
| `system-status` | Show system status and statistics |

## 📊 Data Storage

The system uses JSON files for data persistence:

- `data/user_profiles.json`: User profiles and portfolio data
- `data/portfolio_data.json`: Analysis results and metrics
- `data/sentiment_data.json`: Sentiment data and recommendations

## 🔧 Configuration

Key configuration options in `config.py`:

- **Project paths**: Data and agents directories
- **API keys**: OpenAI, Anthropic (for future LLM integration)
- **Default values**: Risk levels, experience levels, investment goals
- **Data files**: Paths to JSON storage files

## 📈 Portfolio Analysis Features

### Risk Assessment
- Portfolio volatility analysis
- Diversification scoring
- Single stock concentration checks
- Sector concentration analysis
- Risk tolerance alignment

### Recommendations
- Diversification improvements
- Risk tolerance adjustments
- Goal-based investment suggestions
- Constraint-based portfolio optimization

## 🧠 Sentiment Analysis Features

### Natural Language Processing
- Keyword-based sentiment detection
- Market outlook classification (bullish/bearish/neutral)
- Confidence level estimation
- Concern extraction and categorization

### Trend Analysis
- Sentiment history tracking
- Confidence trend analysis
- Risk tolerance change monitoring
- Goal priority evolution

## 🚧 Future Enhancements

### Phase 2: Advanced Analysis Agents
- **StatisticalAnalysisAgent**: Portfolio volatility, Sharpe ratio, diversification metrics
- **FundamentalAnalysisAgent**: Financial metrics, valuation analysis, sector analysis
- **TechnicalAnalysisAgent**: Price trends, technical indicators, market signals

### Phase 3: External Data Integration
- **BrokerAgent**: Real-time portfolio data from brokerage APIs
- **GlobalSentimentAgent**: Market sentiment, macroeconomic trends, news analysis
- **DataIngestionAgent**: Real-time market data, earnings reports, economic indicators

### Phase 4: AI/ML Integration
- **LLM Integration**: OpenAI/Anthropic for advanced natural language processing
- **Machine Learning**: Predictive models for portfolio optimization
- **Sentiment Analysis**: Advanced NLP for emotion and intent detection

### Phase 5: Scalability & Deployment
- **Database Migration**: PostgreSQL for structured storage, Redis for caching
- **API Development**: RESTful API for web/mobile integration
- **Containerization**: Docker deployment with microservices architecture
- **Cloud Deployment**: AWS/Azure/GCP with auto-scaling and monitoring

## 🧪 Testing

Run the system with sample data:

```bash
# Create a test user
python cli.py create-profile

# Add some holdings
python cli.py add-holding <user_id>

# Capture sentiment
python cli.py capture-sentiment <user_id>

# Analyze portfolio
python cli.py analyze-portfolio <user_id>
```

## 📝 Example Usage

### Creating a Complete User Profile

```bash
$ python cli.py create-profile
User ID: john_doe_001
Full Name: John Doe
Age: 35
Annual Income ($): 75000
Risk Level (1-3): 2  # Moderate
Experience Level (1-3): 2  # Intermediate
Investment Goals: 1, 2  # Retirement, Wealth Building
Investment time horizon (years): 20
Current portfolio value ($): 25000
Monthly investment amount ($): 1000
```

### Adding Stock Holdings

```bash
$ python cli.py add-holding john_doe_001
Stock symbol: AAPL
Number of shares: 50
Purchase price per share: 150.00
Current price per share: 175.00
Sector: Technology
```

### Capturing Sentiment

```bash
$ python cli.py capture-sentiment john_doe_001
Market Sentiment (1-3): 1  # Bullish
Confidence level (0-1): 0.7
Describe your feelings: "I'm optimistic about the tech sector growth and believe the market will continue to rise over the next quarter"
```

## 🔒 Security & Privacy

- All data is stored locally in JSON files
- No external API calls in current implementation
- Input validation and sanitization
- Error handling and logging
- Data backup capabilities

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For questions, issues, or contributions, please:
1. Check the existing issues
2. Create a new issue with detailed description
3. Contact the development team

---

**Note**: This is a prototype system designed for development and testing. For production use, additional security measures, database integration, and comprehensive testing would be required.

# Research Quality Controller System

## Overview

The Stock Agent system now includes a sophisticated **Research Quality Controller** based on the [mcp-agent framework's Evaluator-Optimizer pattern](https://github.com/lastmile-ai/mcp-agent). This system ensures high-quality outputs from all agents by continuously monitoring, assessing, and optimizing their performance.

## Key Features

### 🔍 **Quality Assessment**
- **Multi-Metric Evaluation**: Assesses outputs across 7 key quality dimensions
- **Automated Scoring**: Provides quantitative scores (0.0-1.0) for each metric
- **Quality Levels**: Categorizes outputs as Excellent, Good, Acceptable, Poor, or Critical
- **Issue Detection**: Automatically identifies quality issues and provides recommendations

### 📊 **Quality Metrics**

| Metric | Description | Weight | Threshold |
|--------|-------------|--------|-----------|
| **Accuracy** | Data accuracy and validation | 25% | 0.8 |
| **Completeness** | Required information present | 20% | 0.7 |
| **Relevance** | User context alignment | 20% | 0.8 |
| **Consistency** | Alignment with previous outputs | 15% | 0.7 |
| **Timeliness** | Data freshness and recency | 10% | 0.6 |
| **Clarity** | Output structure and readability | 5% | 0.7 |
| **Source Credibility** | Data source reliability | 5% | 0.8 |

### 🔄 **Evaluator-Optimizer Pattern**
- **Evaluator**: Continuously assesses agent outputs for quality
- **Optimizer**: Automatically improves outputs based on quality assessments
- **Feedback Loop**: Provides continuous improvement through quality insights

### 🧠 **Memory Integration**
- **Persistent Quality History**: Stores all quality assessments in the memory bank
- **Performance Tracking**: Monitors agent performance over time
- **Cross-Agent Insights**: Shares quality insights between agents

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   UserAgent     │    │ SentimentAgent  │    │  MasterAgent    │
│                 │    │                 │    │                 │
│ - User profiles │    │ - Sentiment     │    │ - Analysis      │
│ - Portfolio     │    │ - Emotions      │    │ - Coordination  │
│ - Holdings      │    │ - Concerns      │    │ - Reports       │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          └──────────────────────┼──────────────────────┘
                                 │
                    ┌─────────────┴─────────────┐
                    │ Research Quality Controller│
                    │                           │
                    │ - Quality Assessment      │
                    │ - Output Optimization     │
                    │ - Performance Monitoring  │
                    │ - Issue Detection         │
                    └─────────────┬─────────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │     MemoryBank            │
                    │                           │
                    │ - Quality History         │
                    │ - Performance Data        │
                    │ - Cross-Agent Insights    │
                    └───────────────────────────┘
```

## Usage Examples

### 1. Basic Quality Assessment

```python
from agents.research_quality_controller import ResearchQualityController

# Create quality controller
quality_controller = ResearchQualityController()

# Assess an output
assessment = quality_controller.assess_output_quality(
    agent_id="user-agent",
    output_id="profile_123",
    output_type="user_profile",
    output_content={
        "name": "John Doe",
        "risk_level": "moderate",
        "investment_goals": ["retirement"]
    },
    user_id="user123"
)

print(f"Overall quality: {assessment.overall_quality.value}")
print(f"Issues: {assessment.issues}")
print(f"Recommendations: {assessment.recommendations}")
```

### 2. Quality Optimization

```python
# Optimize output based on assessment
optimized_output = quality_controller.optimize_agent_output(
    agent_id="user-agent",
    output_content=original_output,
    assessment=assessment
)

# Optimized output includes quality metadata and improvements
print(f"Quality metadata: {optimized_output['quality_metadata']}")
print(f"Improvements: {optimized_output.get('quality_improvements', [])}")
```

### 3. Performance Monitoring

```python
# Get agent performance report
report = quality_controller.get_agent_performance_report("user-agent")
print(f"Total assessments: {report['total_assessments']}")
print(f"Quality distribution: {report['quality_distribution']}")
print(f"Common issues: {report['common_issues']}")
print(f"Performance trend: {report['performance_trend']}")
```

### 4. Quality History Analysis

```python
# Get quality history for a user
history = quality_controller.get_quality_history("user123")
print(f"Quality assessments: {len(history)}")

# Generate quality summary
summary = quality_controller._generate_quality_summary(history)
print(f"Average metrics: {summary['average_metrics']}")
print(f"Quality distribution: {summary['quality_distribution']}")
```

## MCP Server Integration

The quality controller is fully integrated with the MCP server system:

### Available Tools

| Tool | Description |
|------|-------------|
| `assess_output_quality` | Assess the quality of an agent's output |
| `get_quality_history` | Get quality assessment history |
| `get_agent_performance_report` | Get performance report for an agent |
| `optimize_agent_output` | Optimize output based on quality assessment |
| `set_quality_thresholds` | Update quality thresholds |
| `get_quality_thresholds` | Get current quality thresholds |
| `get_quality_summary` | Get quality summary for a user |
| `search_quality_assessments` | Search quality assessments in memory bank |

### Example MCP Usage

```bash
# Assess output quality
python mcp_servers/quality_controller_mcp.py assess_output_quality \
  --agent_id "user-agent" \
  --output_id "profile_123" \
  --output_type "user_profile" \
  --output_content '{"name": "John Doe", "risk_level": "moderate"}'

# Get agent performance report
python mcp_servers/quality_controller_mcp.py get_agent_performance_report \
  --agent_id "user-agent"

# Set quality thresholds
python mcp_servers/quality_controller_mcp.py set_quality_thresholds \
  --thresholds '{"accuracy": 0.9, "completeness": 0.8}'
```

## Quality Assessment Process

### 1. Output Analysis
```
Agent Output → Quality Controller → Metric Evaluation
```

### 2. Quality Scoring
```
Individual Metrics → Weighted Average → Overall Quality Level
```

### 3. Issue Detection
```
Quality Scores → Threshold Comparison → Issue Identification
```

### 4. Optimization
```
Quality Assessment → Recommendations → Output Optimization
```

### 5. Memory Storage
```
Assessment Results → Memory Bank → Cross-Agent Sharing
```

## Quality Levels

| Level | Score Range | Description |
|-------|-------------|-------------|
| **Excellent** | 0.9-1.0 | Outstanding quality, exceeds all thresholds |
| **Good** | 0.8-0.9 | High quality, meets most thresholds |
| **Acceptable** | 0.7-0.8 | Adequate quality, meets basic requirements |
| **Poor** | 0.5-0.7 | Below standards, significant issues |
| **Critical** | 0.0-0.5 | Unacceptable quality, major problems |

## Configuration

### Quality Thresholds
```python
# Set custom quality thresholds
thresholds = {
    QualityMetric.ACCURACY: 0.9,
    QualityMetric.COMPLETENESS: 0.8,
    QualityMetric.RELEVANCE: 0.9
}
quality_controller.set_quality_thresholds(thresholds)
```

### Memory Bank Integration
```python
# Quality assessments are automatically stored in memory bank
# with appropriate tags and priorities
memory_bank.store_memory(
    agent_id="research-quality-controller",
    memory_type=MemoryType.SHARED_KNOWLEDGE,
    title="Quality Assessment: portfolio_analysis",
    content=assessment.to_dict(),
    tags=["quality_assessment", "excellent", "portfolio_analysis"],
    priority=MemoryPriority.HIGH
)
```

## Testing

Run the comprehensive test suite:

```bash
python test_quality_controller.py
```

The test suite covers:
- ✅ Basic quality assessment operations
- ✅ Quality controller integration with other agents
- ✅ Quality optimization functionality
- ✅ Quality threshold management
- ✅ Individual quality metrics assessment
- ✅ Memory bank integration

## Benefits

### 🎯 **Improved Output Quality**
- Continuous monitoring ensures consistent high-quality outputs
- Automated issue detection prevents quality degradation
- Optimization recommendations improve agent performance

### 📈 **Performance Tracking**
- Historical quality data for trend analysis
- Agent-specific performance reports
- Cross-agent quality insights

### 🔄 **Continuous Improvement**
- Feedback loops enable agent learning
- Quality metrics drive optimization
- Performance trends guide system improvements

### 🛡️ **Quality Assurance**
- Automated quality gates prevent poor outputs
- Consistent quality standards across all agents
- Proactive issue identification and resolution

## Integration with Existing Agents

The quality controller is seamlessly integrated with all existing agents:

### UserAgent Integration
- Quality assessment of user profile creation
- Validation of profile completeness and accuracy
- Optimization of profile data structure

### MasterAgent Integration
- Quality assessment of portfolio analysis
- Validation of analysis completeness and relevance
- Optimization of analysis outputs

### SentimentAgent Integration
- Quality assessment of sentiment analysis
- Validation of sentiment data accuracy
- Optimization of sentiment insights

## Future Enhancements

- **Machine Learning Quality Models**: AI-powered quality assessment
- **Real-time Quality Dashboards**: Web interface for quality monitoring
- **Advanced Optimization**: ML-based output optimization
- **Quality Prediction**: Predictive quality assessment
- **Custom Quality Metrics**: Domain-specific quality criteria
- **Quality Analytics**: Advanced quality trend analysis

## Troubleshooting

### Common Issues

1. **Low Quality Scores**: Check output completeness and data sources
2. **High Issue Count**: Review quality thresholds and output structure
3. **Performance Degradation**: Analyze quality history and trends
4. **Memory Bank Errors**: Verify memory bank configuration and permissions

### Debug Mode

Enable detailed quality assessment logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Quality Monitoring

Monitor quality trends:
```python
# Get quality summary
summary = quality_controller._generate_quality_summary(assessments)
print(f"Quality trend: {summary['quality_distribution']}")
```

## Conclusion

The Research Quality Controller transforms the Stock Agent system into a self-monitoring, self-improving platform that ensures consistent high-quality outputs. By implementing the Evaluator-Optimizer pattern from the mcp-agent framework, the system provides continuous quality assurance and optimization, making it production-ready for real-world financial analysis applications.

The quality controller is fully integrated with the existing memory bank and agent coordination systems, providing a comprehensive quality management solution that scales with the system's growth and complexity.

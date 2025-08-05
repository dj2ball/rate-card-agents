# AI-Powered Rate Card Research System

A multi-agent AI system that automates the rate card research process using LLM-powered agents for job title taxonomy mapping, market research, and rate analysis.

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set OpenAI API Key**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

3. **Start the Server**
   ```bash
   source venv/bin/activate
   python -m src.main
   ```

4. **Run Demo**
   ```bash
   # In another terminal
   python demo.py
   
   # Or interactive mode
   python demo.py interactive
   ```

## Architecture

This MVP demonstrates a **multi-agent orchestration system** with:

- **Orchestrator Agent**: Manages workflow and coordinates other agents
- **Taxonomy Mapper Agent**: Standardizes and expands job titles using GPT-4o-mini
- **Market Researcher Agent**: Searches vector store for similar roles and market data
- **Rate Analyzer Agent**: Calculates statistical rates and provides recommendations
- **Communication System**: Async message bus with priority queues
- **RAG System**: Qdrant vector store with OpenAI embeddings

## API Endpoints

### Generate Rate Card
```bash
curl -X POST "http://localhost:8000/generate-rate-card" \
  -H "Content-Type: application/json" \
  -d '{
    "job_title": "Senior Full Stack Developer",
    "location": "San Francisco", 
    "seniority": "Senior"
  }'
```

### Search Rates
```bash
curl "http://localhost:8000/search-rates?job_title=Software Engineer&location=Seattle"
```

### Interactive Documentation
Visit `http://localhost:8000/docs` for Swagger UI

## Sample Output

```json
{
  "request_id": "req_1234567890",
  "job_title": "Senior Full Stack Developer",
  "standardized_title": "Senior Software Engineer",
  "location": "San Francisco",
  "hourly_rates": {
    "p25": 140.0,
    "p50": 165.0,
    "p75": 190.0,
    "p90": 215.0
  },
  "recommended_range": {
    "min": 140.0,
    "max": 190.0,
    "target": 165.0
  },
  "confidence_score": 0.85,
  "core_skills": ["JavaScript", "React", "Node.js", "Python", "AWS"],
  "job_family": "Engineering",
  "similar_roles_analyzed": 45,
  "processing_time": 3.2
}
```

## Agent Workflow

1. **User Request**: API receives job title, location, seniority
2. **Orchestrator**: Initiates workflow and manages agent coordination  
3. **Taxonomy Mapper**: Expands job title to 5-10 variations with GPT-4o-mini
4. **Market Researcher**: Searches vector store for similar roles using embeddings
5. **Rate Analyzer**: Calculates percentiles and recommendations with LLM insights
6. **Response**: Returns structured rate card with justification

## AI vs Algorithmic Processing

### LLM-Powered (GPT-4o-mini + OpenAI Embeddings):
- Job title standardization & expansion
- Skills extraction from job descriptions
- Market insights and trend analysis
- Rate recommendation reasoning
- Text → vector embeddings

### Algorithmic/Hard-coded:
- Statistical calculations (percentiles, std dev)
- Location multipliers (SF: 1.4x, NYC: 1.3x, Remote: 0.95x)
- Seniority adjustments (Junior: 0.8x, Senior: 1.3x, Principal: 1.8x)
- Confidence scoring (4-factor weighted formula)
- Message routing and workflow orchestration

## Confidence Score Calculation

Algorithmically calculated using weighted factors:
- **Data Quantity (30%)**: More data points = higher confidence
- **Data Recency (30%)**: Recent data (≤90 days) = higher confidence
- **Location Match (20%)**: Geographic relevance
- **Title Relevance (20%)**: Job title similarity overlap

## Demo vs Production

| Feature | Demo | Production |
|---------|------|------------|
| **Data Source** | 50 synthetic records | 1M+ real job postings |
| **APIs** | Mock data generator | Indeed, LinkedIn, Glassdoor |
| **Storage** | In-memory Qdrant | PostgreSQL + Redis + S3 |
| **Response Time** | ~40 seconds | ~5 seconds (with caching) |
| **Confidence** | 40-60% (limited data) | 80-95% (robust dataset) |

## Performance Characteristics

- **LLM API Calls**: ~35 seconds (88% of total time)
- **Statistical Calculations**: ~0.1 seconds
- **Vector Search**: ~0.5 seconds  
- **Agent Handoffs**: ~0.1 seconds
- **Total Processing**: ~40 seconds

## System Diagrams

View detailed architecture and data flow diagrams:
```bash
python generate_diagrams.py
```

Or see `system_diagrams.md` for Mermaid flowcharts.

## Tech Stack

- **Backend**: FastAPI + Python 3.10+
- **AI/LLM**: OpenAI GPT-4o-mini + Embeddings API
- **Agent Framework**: LangChain with custom orchestration
- **Vector DB**: Qdrant (persistent storage)
- **Data**: 50+ realistic mock rate records

## Key Features Demonstrated

- Multi-agent orchestration with async communication
- LLM integration (GPT-4o-mini) for intelligent processing
- Vector similarity search with Qdrant
- Statistical rate analysis with confidence scoring
- RESTful API with structured responses
- Agent message passing and workflow tracking
- Clear distinction between AI and algorithmic processing

## Next Steps for Production

1. **External Data Sources**: Connect to real job boards (Indeed, LinkedIn, etc.)
2. **Persistent Storage**: Use PostgreSQL + persistent Qdrant
3. **Authentication**: Add API key management  
4. **Caching**: Redis for frequently accessed rate cards
5. **Monitoring**: Add logging, metrics, and error tracking
6. **Scale**: Deploy with Docker/Kubernetes

## License

MIT License - see LICENSE file for details.

---

**This MVP demonstrates the complete agentic workflow from job title input through final rate card generation, showing clear agent handoffs and multi-step processing with both AI-powered and algorithmic components.**
# AI-Powered Rate Card Research System - 1-Day MVP Plan

## Overview
Build a working demonstration of a multi-agent system that researches and generates rate cards using LLM-powered agents orchestrated with LangChain/CrewAI patterns.

## Architecture Components

### 1. Multi-Agent Orchestration Framework

```python
# agents/orchestrator.py
from langchain.agents import AgentExecutor
from langchain.memory import ConversationBufferMemory
from typing import Dict, List, Any

class RateCardOrchestrator:
    """
    Central orchestrator managing agent workflows and communication
    """
    def __init__(self):
        self.agents = {
            'taxonomy_mapper': TaxonomyMapperAgent(),
            'market_researcher': MarketResearchAgent(),
            'rate_analyzer': RateAnalyzerAgent()
        }
        self.memory = ConversationBufferMemory()
        self.workflow_state = {}
    
    async def process_rate_card_request(self, job_title: str, location: str, seniority: str) -> Dict:
        """
        Main workflow orchestration
        """
        # Step 1: Taxonomy mapping and expansion
        taxonomy_result = await self.agents['taxonomy_mapper'].process({
            'job_title': job_title,
            'seniority': seniority,
            'context': self.workflow_state
        })
        
        # Step 2: Market research with expanded titles
        research_result = await self.agents['market_researcher'].process({
            'job_titles': taxonomy_result['expanded_titles'],
            'location': location,
            'skills': taxonomy_result['core_skills'],
            'context': self.workflow_state
        })
        
        # Step 3: Rate analysis and calculation
        analysis_result = await self.agents['rate_analyzer'].process({
            'market_data': research_result['rate_data'],
            'job_profile': taxonomy_result,
            'location': location,
            'context': self.workflow_state
        })
        
        return self.compile_rate_card(analysis_result)
```

### 2. LLM-Based Agent Implementations

#### Taxonomy Mapper Agent
```python
# agents/taxonomy_mapper.py
from langchain.prompts import ChatPromptTemplate
from langchain.chat_models import ChatOpenAI

class TaxonomyMapperAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a job taxonomy expert. Your role is to:
            1. Standardize job titles to industry standards
            2. Identify similar/related job titles
            3. Extract core skills and competencies
            4. Map seniority levels accurately
            
            Always return structured JSON with:
            - standardized_title
            - expanded_titles (list of 5-10 similar titles)
            - core_skills (list)
            - seniority_mapping
            - job_family"""),
            ("human", """Analyze this job title:
            Title: {job_title}
            Seniority: {seniority}
            
            Provide comprehensive taxonomy mapping.""")
        ])
    
    async def process(self, input_data: Dict) -> Dict:
        chain = self.prompt | self.llm | JsonOutputParser()
        return await chain.ainvoke(input_data)
```

#### Market Research Agent
```python
# agents/market_researcher.py
class MarketResearchAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)
        self.vector_store = self._init_vector_store()
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a market research specialist. Your role is to:
            1. Search for relevant rate data across multiple sources
            2. Identify market trends and patterns
            3. Consider location-based adjustments
            4. Gather competitive intelligence
            
            Use the provided job titles and skills to find the most relevant rate data.
            Consider factors like: company size, industry, remote vs onsite, contract type."""),
            ("human", """Research rates for:
            Job Titles: {job_titles}
            Location: {location}
            Key Skills: {skills}
            
            Search our database and provide comprehensive rate findings.""")
        ])
    
    async def process(self, input_data: Dict) -> Dict:
        # Vector similarity search for relevant rate data
        similar_roles = await self._vector_search(input_data['job_titles'])
        
        # LLM analysis of found data
        analysis_prompt = self.prompt.format(**input_data)
        analysis = await self.llm.ainvoke(analysis_prompt)
        
        return {
            'rate_data': similar_roles,
            'market_insights': analysis,
            'confidence_score': self._calculate_confidence(similar_roles)
        }
```

#### Rate Analyzer Agent
```python
# agents/rate_analyzer.py
class RateAnalyzerAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a compensation analyst. Your role is to:
            1. Analyze market rate data statistically
            2. Calculate percentiles (25th, 50th, 75th, 90th)
            3. Apply location and seniority adjustments
            4. Provide confidence intervals
            5. Recommend rate ranges with justification
            
            Consider: market conditions, skill scarcity, location cost of living."""),
            ("human", """Analyze this rate data:
            Market Data: {market_data}
            Job Profile: {job_profile}
            Location: {location}
            
            Calculate recommended hourly rates with statistical analysis.""")
        ])
    
    async def process(self, input_data: Dict) -> Dict:
        # Statistical analysis
        rates = self._extract_rates(input_data['market_data'])
        percentiles = self._calculate_percentiles(rates)
        
        # LLM-enhanced analysis
        llm_analysis = await self.llm.ainvoke(self.prompt.format(**input_data))
        
        return {
            'hourly_rates': {
                'p25': percentiles['p25'],
                'p50': percentiles['p50'],
                'p75': percentiles['p75'],
                'p90': percentiles['p90']
            },
            'recommended_range': llm_analysis['recommended_range'],
            'justification': llm_analysis['justification'],
            'confidence': llm_analysis['confidence_score']
        }
```

### 3. Agent Communication Patterns

```python
# agents/communication.py
from dataclasses import dataclass
from typing import Any, Optional

@dataclass
class AgentMessage:
    """Standard message format for inter-agent communication"""
    sender: str
    recipient: str
    message_type: str  # 'request', 'response', 'error'
    payload: Dict[str, Any]
    correlation_id: str
    timestamp: float

class AgentCommunicationBus:
    """Message bus for agent communication"""
    def __init__(self):
        self.message_queue = asyncio.Queue()
        self.handlers = {}
    
    async def send_message(self, message: AgentMessage):
        await self.message_queue.put(message)
        
    async def register_handler(self, agent_id: str, handler):
        self.handlers[agent_id] = handler
    
    async def process_messages(self):
        while True:
            message = await self.message_queue.get()
            if message.recipient in self.handlers:
                await self.handlers[message.recipient](message)
```

### 4. RAG System for Rate Data

```python
# rag/vector_store.py
from langchain.vectorstores import Qdrant
from langchain.embeddings import OpenAIEmbeddings
import qdrant_client

class RateDataRAG:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings()
        self.client = qdrant_client.QdrantClient(":memory:")  # In-memory for MVP
        self.collection_name = "rate_cards"
        self._init_collection()
    
    def _init_collection(self):
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=qdrant_client.models.VectorParams(
                size=1536,  # OpenAI embedding size
                distance=qdrant_client.models.Distance.COSINE
            )
        )
    
    async def add_rate_data(self, rate_data: Dict):
        """Add rate card data to vector store"""
        text = f"""
        Job Title: {rate_data['job_title']}
        Location: {rate_data['location']}
        Seniority: {rate_data['seniority']}
        Skills: {', '.join(rate_data['skills'])}
        Hourly Rate: ${rate_data['hourly_rate']}
        Date: {rate_data['date']}
        """
        
        embedding = await self.embeddings.aembed_query(text)
        
        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                qdrant_client.models.PointStruct(
                    id=rate_data['id'],
                    vector=embedding,
                    payload=rate_data
                )
            ]
        )
    
    async def search_similar_roles(self, job_title: str, skills: List[str], limit: int = 20):
        """Vector similarity search for similar roles"""
        query_text = f"Job Title: {job_title} Skills: {', '.join(skills)}"
        query_embedding = await self.embeddings.aembed_query(query_text)
        
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=limit
        )
        
        return [hit.payload for hit in results]
```

### 5. Prompt Engineering Templates

```python
# prompts/templates.py

TAXONOMY_MAPPER_PROMPT = """You are an expert in job taxonomy and classification.

Given a job title, you must:
1. Standardize it to the most common industry term
2. Generate 5-10 similar or related job titles that companies might use
3. Extract the core technical and soft skills typically required
4. Map the seniority level to: Entry, Mid, Senior, Lead, Principal, Executive

Example Input: "Sr. Full Stack Engineer"
Example Output:
{
    "standardized_title": "Senior Full Stack Developer",
    "expanded_titles": [
        "Senior Software Engineer",
        "Senior Full Stack Engineer",
        "Senior Web Developer",
        "Senior Application Developer",
        "Full Stack Software Engineer III"
    ],
    "core_skills": ["JavaScript", "React", "Node.js", "SQL", "REST APIs", "Git"],
    "seniority_mapping": "Senior",
    "job_family": "Software Engineering"
}

Now analyze: {input}
"""

MARKET_RESEARCH_PROMPT = """You are a compensation market researcher.

Analyze the provided rate data and identify:
1. Market rate ranges by percentile
2. Factors affecting rates (location, skills, experience)
3. Recent trends (increasing/decreasing/stable)
4. Outliers and their explanations

Provide insights on:
- Why certain roles command higher rates
- Location-based adjustments needed
- Skill premiums observed
- Contract vs permanent rate differences

Data to analyze: {data}
"""

RATE_ANALYZER_PROMPT = """You are a compensation analyst specializing in contractor rates.

Based on the market data provided, calculate:
1. Statistical percentiles (25th, 50th, 75th, 90th)
2. Recommended rate range with justification
3. Confidence level in the recommendation
4. Key factors influencing the rate

Consider:
- Location cost of living index
- Skill scarcity/demand
- Seniority premium
- Market conditions

Provide a structured analysis with clear recommendations.

Input data: {input}
"""
```

### 6. Mock Data Generator

```python
# data/mock_generator.py
import random
from datetime import datetime, timedelta

class MockRateDataGenerator:
    def __init__(self):
        self.job_titles = [
            "Software Engineer", "Data Scientist", "DevOps Engineer",
            "Product Manager", "UI/UX Designer", "Project Manager",
            "Business Analyst", "QA Engineer", "Cloud Architect"
        ]
        self.locations = ["San Francisco", "New York", "Austin", "Seattle", "Remote"]
        self.seniority_levels = ["Junior", "Mid", "Senior", "Lead", "Principal"]
        
    def generate_rate_data(self, count: int = 100):
        """Generate mock rate card data"""
        data = []
        for i in range(count):
            job_title = random.choice(self.job_titles)
            seniority = random.choice(self.seniority_levels)
            location = random.choice(self.locations)
            
            # Base rate with adjustments
            base_rate = random.randint(50, 150)
            location_multiplier = {
                "San Francisco": 1.4,
                "New York": 1.3,
                "Seattle": 1.2,
                "Austin": 1.0,
                "Remote": 0.9
            }[location]
            
            seniority_multiplier = {
                "Junior": 0.7,
                "Mid": 1.0,
                "Senior": 1.3,
                "Lead": 1.5,
                "Principal": 1.8
            }[seniority]
            
            hourly_rate = int(base_rate * location_multiplier * seniority_multiplier)
            
            data.append({
                'id': f"rate_{i}",
                'job_title': f"{seniority} {job_title}",
                'location': location,
                'seniority': seniority,
                'hourly_rate': hourly_rate,
                'skills': self._generate_skills(job_title),
                'date': (datetime.now() - timedelta(days=random.randint(0, 180))).isoformat(),
                'source': random.choice(['LinkedIn', 'Indeed', 'Glassdoor', 'Direct'])
            })
        
        return data
```

### 7. Main Application Flow

```python
# main.py
import asyncio
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class RateCardRequest(BaseModel):
    job_title: str
    location: str
    seniority: str

class RateCardResponse(BaseModel):
    job_title: str
    standardized_title: str
    location: str
    hourly_rates: Dict[str, float]
    confidence_score: float
    market_insights: str
    similar_roles_analyzed: int

@app.post("/generate-rate-card", response_model=RateCardResponse)
async def generate_rate_card(request: RateCardRequest):
    """Main endpoint for rate card generation"""
    orchestrator = RateCardOrchestrator()
    
    try:
        result = await orchestrator.process_rate_card_request(
            job_title=request.job_title,
            location=request.location,
            seniority=request.seniority
        )
        return RateCardResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.on_event("startup")
async def startup_event():
    """Initialize system with mock data"""
    rag_system = RateDataRAG()
    generator = MockRateDataGenerator()
    mock_data = generator.generate_rate_data(100)
    
    for data in mock_data:
        await rag_system.add_rate_data(data)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Implementation Timeline (8 hours)

### Hour 1-2: Core Framework Setup
- Set up project structure and dependencies
- Implement orchestrator and communication bus
- Create base agent classes

### Hour 3-4: Agent Implementation
- Build Taxonomy Mapper Agent with prompts
- Implement Market Research Agent
- Create Rate Analyzer Agent

### Hour 5-6: RAG System
- Set up vector store (Qdrant in-memory)
- Implement embedding and search functionality
- Create mock data generator and populate

### Hour 7: Integration
- Connect all agents through orchestrator
- Implement workflow logic
- Add error handling and fallbacks

### Hour 8: Testing and Demo
- Create FastAPI endpoints
- Test full workflow
- Prepare demo scenarios
- Document API usage

## Key Dependencies

```txt
# requirements.txt
langchain==0.1.0
langchain-openai==0.0.2
qdrant-client==1.7.0
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
numpy==1.24.3
pandas==2.0.3
python-dotenv==1.0.0
```

## Demo Scenarios

1. **Software Engineer Rate Card**
   - Input: "Senior Full Stack Developer", "San Francisco", "Senior"
   - Shows: Taxonomy expansion, market research, rate analysis

2. **Emerging Role**
   - Input: "AI Prompt Engineer", "Remote", "Mid"
   - Demonstrates: Handling of new job titles, skill extraction

3. **Location Comparison**
   - Same role across different locations
   - Shows: Geographic rate adjustments

## Success Metrics

- Agents successfully communicate and pass context
- LLM generates relevant job title expansions
- Vector search returns similar roles
- Rate calculations are statistically sound
- Full workflow completes in < 30 seconds

This MVP demonstrates the core AI/LLM capabilities while keeping implementation achievable in one day.
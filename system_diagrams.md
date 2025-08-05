# Rate Card System - Architecture Diagrams

## System Architecture Overview

```mermaid
graph TB
    User[👤 User/Client] -->|HTTP Request| API[🌐 FastAPI Server]
    API -->|JSON Response| User
    
    API --> Orchestrator[🎭 Orchestrator Agent]
    
    Orchestrator --> MessageBus[🔄 Message Bus<br/>Priority Queue<br/>Async Routing]
    
    MessageBus --> TaxonomyAgent[🤖 Taxonomy Mapper<br/>• GPT-4 LLM<br/>• Job Analysis<br/>• Skill Extraction]
    MessageBus --> MarketAgent[🔍 Market Researcher<br/>• Vector Search<br/>• Rate Collection<br/>• Statistics]
    MessageBus --> RateAgent[📊 Rate Analyzer<br/>• Calculations<br/>• GPT-4 Reasoning<br/>• Confidence]
    
    TaxonomyAgent -->|API Call| OpenAI_GPT4[🌐 OpenAI GPT-4]
    MarketAgent -->|API Call| OpenAI_Embed[🌐 OpenAI Embeddings]
    MarketAgent --> VectorDB[🗄️ Qdrant Vector DB]
    RateAgent -->|API Call| OpenAI_GPT4
    RateAgent --> StatAlgo[🧮 Statistical Algorithms]
    
    VectorDB --> MockData[📂 Mock Data Generator<br/>50+ Job Records]
    
    classDef aiNode fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef algoNode fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef dataNode fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    
    class TaxonomyAgent,OpenAI_GPT4,OpenAI_Embed aiNode
    class StatAlgo,MessageBus algoNode
    class VectorDB,MockData dataNode
```

## Data Flow Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI
    participant O as Orchestrator
    participant MB as Message Bus
    participant TM as Taxonomy Mapper
    participant MR as Market Researcher
    participant RA as Rate Analyzer
    participant GPT as OpenAI GPT-4
    participant EMB as OpenAI Embeddings
    participant VDB as Vector DB
    
    U->>API: POST /generate-rate-card
    API->>O: process_rate_card_request()
    
    Note over O,MB: Step 1: Taxonomy Mapping
    O->>MB: task_request(taxonomy)
    MB->>TM: process(job_title)
    TM->>GPT: analyze job title
    GPT-->>TM: standardized_title, skills, family
    TM->>MB: task_response(taxonomy_result)
    MB->>O: taxonomy complete
    
    Note over O,MB: Step 2: Market Research  
    O->>MB: task_request(research)
    MB->>MR: process(expanded_titles)
    MR->>EMB: generate embeddings
    EMB-->>MR: vector embeddings
    MR->>VDB: similarity search
    VDB-->>MR: similar roles data
    MR->>MB: task_response(market_data)
    MB->>O: research complete
    
    Note over O,MB: Step 3: Rate Analysis
    O->>MB: task_request(analysis)
    MB->>RA: process(market_data)
    Note over RA: Statistical calculations
    RA->>GPT: rate reasoning request
    GPT-->>RA: justification & recommendations
    RA->>MB: task_response(rate_analysis)
    MB->>O: analysis complete
    
    O->>API: compiled rate card
    API->>U: JSON response
```

## AI vs Algorithmic Processing

```mermaid
graph LR
    subgraph "🤖 AI/LLM Processing"
        A1[Job Title<br/>Standardization]
        A2[Skills Extraction]
        A3[Job Family<br/>Classification]
        A4[Rate Justification]
        A5[Market Insights]
        A6[Text → Vectors]
    end
    
    subgraph "🧮 Algorithmic Processing"
        B1[Percentile<br/>Calculations]
        B2[Location<br/>Multipliers]
        B3[Seniority<br/>Adjustments]
        B4[Skill Premiums]
        B5[Confidence<br/>Scoring]
        B6[Vector Search]
    end
    
    subgraph "📊 Data Sources"
        C1[Mock Data<br/>Generator]
        C2[Hard-coded<br/>Multipliers]
        C3[Base Rate<br/>Tables]
    end
    
    A1 --> GPT4[OpenAI GPT-4]
    A2 --> GPT4
    A3 --> GPT4
    A4 --> GPT4
    A5 --> GPT4
    A6 --> EMBED[OpenAI Embeddings]
    
    B1 --> STATS[Python Statistics]
    B2 --> DICT[Dictionary Lookup]
    B3 --> MULT[Multiplication]
    B4 --> COND[Conditional Logic]
    B5 --> FORMULA[4-Factor Formula]
    B6 --> QDRANT[Qdrant Similarity]
    
    classDef aiBox fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef algoBox fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef dataBox fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    
    class A1,A2,A3,A4,A5,A6,GPT4,EMBED aiBox
    class B1,B2,B3,B4,B5,B6,STATS,DICT,MULT,COND,FORMULA,QDRANT algoBox
    class C1,C2,C3 dataBox
```

## Production vs Demo Architecture

```mermaid
graph TB
    subgraph "🧪 DEMO Architecture"
        D1[Mock Data<br/>Generator<br/>50 records]
        D2[In-Memory<br/>Qdrant<br/>Lost on restart]
        D3[Hard-coded<br/>Multipliers<br/>8 locations]
        D4[Single Server<br/>No caching<br/>~40s response]
    end
    
    subgraph "🚀 PRODUCTION Architecture"
        P1[Job Board APIs<br/>Indeed, LinkedIn<br/>1M+ records]
        P2[Persistent DB<br/>PostgreSQL + Redis<br/>Historical data]
        P3[Dynamic Multipliers<br/>Real-time COL data<br/>1000+ locations]
        P4[Microservices<br/>Load balancer<br/>~5s response]
    end
    
    D1 -.->|Migration| P1
    D2 -.->|Migration| P2
    D3 -.->|Migration| P3
    D4 -.->|Migration| P4
    
    classDef demoBox fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef prodBox fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    
    class D1,D2,D3,D4 demoBox
    class P1,P2,P3,P4 prodBox
```

## Confidence Score Calculation

The confidence score is calculated algorithmically using a 4-factor weighted formula:

```
confidence_score = (data_quantity * 0.3) + 
                  (data_recency * 0.3) + 
                  (location_match * 0.2) + 
                  (title_relevance * 0.2)
```

**Factors:**
- **Data Quantity (30%)**: More data points = higher confidence
  - ≥20 points: 0.3, ≥10 points: 0.2, ≥5 points: 0.1
- **Data Recency (30%)**: Recent data (≤90 days) = higher confidence
  - Ratio of recent data to total data
- **Location Match (20%)**: Geographic relevance
  - Exact location matches / total data points
- **Title Relevance (20%)**: Job title similarity
  - Overlapping titles between search and results

## Performance Characteristics

| Component | Processing Time | Type |
|-----------|-----------------|------|
| 🤖 LLM API Calls | ~35 seconds (88%) | Network + GPU |
| 🧮 Statistical Calc | ~0.1 seconds (0.3%) | Local CPU |
| 🗄️ Vector Search | ~0.5 seconds (1.3%) | Qdrant DB |
| 🔄 Agent Handoffs | ~0.1 seconds (0.3%) | Message Bus |
| 📊 Data Processing | ~4.0 seconds (10.1%) | I/O + Memory |
| **Total** | **~40 seconds** | **100%** |

The system is currently **I/O bound** due to LLM API calls. In production with caching and optimizations, response times would drop to ~5 seconds.
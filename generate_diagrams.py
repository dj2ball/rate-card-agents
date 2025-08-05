#!/usr/bin/env python3
"""
Generate Data Flow and AI Pattern Diagrams for Rate Card System
"""

def print_system_architecture():
    """System Architecture Overview"""
    print("""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    AI-POWERED RATE CARD RESEARCH SYSTEM                      ║
║                           System Architecture                                ║
╚═══════════════════════════════════════════════════════════════════════════════╝

    ┌─────────────────┐    HTTP Request    ┌─────────────────────────────────────┐
    │                 │ ─────────────────> │          FastAPI Server            │
    │   User/Client   │                    │     (Async Request Handler)        │
    │                 │ <───────────────── │                                     │
    └─────────────────┘    JSON Response   └─────────────────────────────────────┘
                                                            │
                                                            ▼
    ┌─────────────────────────────────────────────────────────────────────────────┐
    │                     🎭 ORCHESTRATOR AGENT                                  │
    │                   (Workflow Coordination)                                  │
    │  • Manages agent communication                                             │
    │  • Coordinates 3-step workflow                                             │
    │  • Compiles final results                                                  │
    └─────────────────────────────────────────────────────────────────────────────┘
                                    │
                         ┌──────────┼──────────┐
                         ▼          ▼          ▼
    ┌─────────────────────────────────────────────────────────────────────────────┐
    │                        🔄 MESSAGE BUS                                      │
    │                 (Agent Communication System)                               │
    │  • Priority-based message queue                                            │
    │  • Async message routing                                                   │
    │  • Correlation ID tracking                                                 │
    └─────────────────────────────────────────────────────────────────────────────┘
                         ┌──────────┼──────────┐
                         ▼          ▼          ▼
    ┌──────────────┐ ┌──────────────┐ ┌─────────────────┐
    │  🤖 TAXONOMY │ │ 🔍 MARKET   │ | 📊 RATE         │
    │   MAPPER     │ │  RESEARCHER  │ │  ANALYZER       │
    │              │ │              │ │                 │
    │ • GPT-4o-mini| |              | |                 |
    |       LLM    │ │ • Vector DB  │ │ • Statistics    │
    │ • Job Title  │ │ • Similarity │ │ • GPT-4 LLM     │
    │   Analysis   │ │   Search     │ │ • Confidence    │
    │ • Skills     │ │ • Rate Data  │ │   Scoring       │
    │   Extraction │ │   Collection │ │                 │
    └──────────────┘ └──────────────┘ └─────────────────┘
            │                 │                  │
            ▼                 ▼                  ▼
    ┌──────────────┐ ┌──────────────┐ ┌─────────────────┐
    │ 🌐 OpenAI    │ │ 🗄️ Qdrant    │ │ 🧮 Statistical  │
    │   GPT-4 API  │ │  Vector DB   │ │   Algorithms    │
    │              │ │              │ │                 │
    │ • Chat       │ │ • Embeddings │ │ • Percentiles   │
    │   Completion │ │ • Similarity │ │ • Multipliers   │
    │ • Structured │ │   Search     │ │ • Confidence    │
    │   Output     │ │ • Metadata   │ │   Calculation   │
    └──────────────┘ └──────────────┘ └─────────────────┘
            │                 │
            ▼                 ▼
    ┌──────────────┐ ┌──────────────┐
    │ 🌐 OpenAI    │ │ 📂 Mock Data │
    │ Embeddings   │ │  Generator   │
    │   API        │ │              │
    │              │ │ • 50+ Jobs   │
    │ • Text →     │ │ • Realistic  │
    │   Vectors    │ │   Rates      │
    │ • 1536-dim   │ │ • Location   │
    │   Vectors    │ │   Variants   │
    └──────────────┘ └──────────────┘

Legend:
🤖 = LLM/AI Processing    🧮 = Algorithmic/Hard-coded    📊 = Data Processing
🔄 = Communication        🗄️ = Data Storage              🌐 = External API
""")

def print_data_flow_diagram():
    """Detailed Data Flow Through System"""
    print("""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                              DATA FLOW DIAGRAM                                ║
║                        (3-Step Agentic Workflow)                              ║
╚═══════════════════════════════════════════════════════════════════════════════╝

INPUT:
┌─────────────────────────────────────────────────────────────────────────────┐
│ User Request: {"job_title": "Senior Software Engineer",                     │
│               "location": "San Francisco", "seniority": "Senior"}           │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
╭─────────────────────────────────────────────────────────────────────────────╮
│                    🎭 ORCHESTRATOR AGENT                                    │
│ • Receives request → Creates workflow state → Initiates agent sequence      │
╰─────────────────────────────────────────────────────────────────────────────╯
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          STEP 1: TAXONOMY MAPPING                           │
│                             🤖 AI-POWERED                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│ Input:  "Senior Software Engineer"                                          │
│         ↓                                                                   │
│ 🌐 OpenAI GPT-4o-mini API Call                                              │
│         ↓                                                                   │
│ Output: {                                                                   │
│   "standardized_title": "Senior Software Engineer",                         │
│   "expanded_titles": ["Senior SWE", "Sr Software Dev", ...],                │
│   "core_skills": ["Python", "JavaScript", "System Design", ...],            │
│   "job_family": "Engineering",                                              │
│   "confidence_score": 0.9                                                   │
│ }                                                                           │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼ (Agent handoff via Message Bus)
┌─────────────────────────────────────────────────────────────────────────────┐
│                         STEP 2: MARKET RESEARCH                             │
│                        🔍 VECTOR SEARCH + 🧮 STATS                         │
├─────────────────────────────────────────────────────────────────────────────┤
│ Input:  Expanded titles + location + skills                                 │
│         ↓                                                                   │
│ 🌐 OpenAI Embeddings API (text → vectors)                                   │
│         ↓                                                                   │
│ 🗄️ Qdrant Vector Search (similarity matching)                               │
│         ↓                                                                   │
│ 🧮 Location Multipliers (hard-coded: SF = 1.4x)                             │
│         ↓                                                                   │
│ 🧮 Confidence Calculation (4-factor algorithm)                              │
│         ↓                                                                   │
│ Output: {                                                                   │
│   "rate_data": [8 similar roles found],                                     │
│   "statistics": {p25: $188, p50: $198, p75: $273, p90: $273},               │
│   "confidence_score": 0.42,                                                 │
│   "location_index": 1.4                                                     │
│ }                                                                           │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼ (Agent handoff via Message Bus)
┌─────────────────────────────────────────────────────────────────────────────┐
│                          STEP 3: RATE ANALYSIS                              │
│                         🧮 CALCULATIONS + 🤖 LLM                           │
├─────────────────────────────────────────────────────────────────────────────┤
│ Input:  Market data + job profile + location                                │
│         ↓                                                                   │
│ 🧮 Statistical Calculations:                                                │
│    • Percentile calculations (P25, P50, P75, P90)                           │
│    • Seniority multipliers (Senior = 1.3x)                                  │
│    • Skill premiums (specialized = +15%)                                    │
│         ↓                                                                   │
│ 🌐 OpenAI GPT-4o-mini API Call (rate reasoning)                             │
│         ↓                                                                   │
│ 🧮 Combined Confidence Score (data + LLM confidence)                        │
│         ↓                                                                   │
│ Output: {                                                                   │
│   "hourly_rates": {p25: $188.50, p50: $198.25, ...},                        │
│   "recommended_range": {min: $199.88, max: $259.50},                        │
│   "justification": "Based on 75th percentile market rate...",               │
│   "confidence": 0.42                                                        │
│ }                                                                           │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼ (Return to Orchestrator)
╭─────────────────────────────────────────────────────────────────────────────╮
│                    🎭 ORCHESTRATOR FINAL ASSEMBLY                           │
│ • Compiles all agent results → Creates unified rate card → Returns JSON     │
╰─────────────────────────────────────────────────────────────────────────────╯
                                    │
                                    ▼
FINAL OUTPUT:
┌─────────────────────────────────────────────────────────────────────────────┐
│ Rate Card: {                                                                │
│   "request_id": "req_1754346717.876503",                                    │
│   "job_title": "Senior Software Engineer",                                  │
│   "standardized_title": "Senior Software Engineer",                         │
│   "hourly_rates": {p25: $188.50, p50: $198.25, p75: $273.00, ...},          │
│   "recommended_range": {min: $199.88, max: $259.50},                        │
│   "confidence_score": 0.42,                                                 │
│   "processing_time": 39.57,                                                 │
│   "generated_at": "2025-01-04T23:25:17"                                     │
│ }                                                                           │
└─────────────────────────────────────────────────────────────────────────────┘

🔄 Total Process Time: ~40 seconds (includes LLM API calls)
📊 Agent Handoffs: 3 sequential steps with async message passing
🎯 Success Rate: High confidence multi-agent coordination
""")

def print_ai_vs_algorithmic_breakdown():
    """Show what's AI vs algorithmic processing"""
    print("""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                          AI vs ALGORITHMIC PROCESSING                         ║
║                        (What's Smart vs What's Code)                          ║
╚═══════════════════════════════════════════════════════════════════════════════╝

🤖 LLM/AI-POWERED COMPONENTS:
┌─────────────────────────────────────────────────────────────────────────────┐
│ TAXONOMY MAPPER AGENT:                                                      │
│ ├─ Job title standardization        → GPT-4o-mini API call                  │
│ ├─ Job family classification        → GPT-4o-mini analysis                  │
│ ├─ Core skills extraction           → GPT-4o-mini reasoning                 │
│ └─ Similar title generation         → GPT-4o-mini creativity                │
│                                                                             │
│ MARKET RESEARCHER AGENT:                                                    │
│ ├─ Text → Vector embeddings         → OpenAI Embeddings API                 │
│ └─ Market insights generation       → GPT-4o-mini analysis                  │
│                                                                             │
│ RATE ANALYZER AGENT:                                                        │
│ ├─ Rate recommendation reasoning    → GPT-4o-mini structured output         │
│ ├─ Market positioning advice        → GPT-4o-mini analysis                  │
│ └─ Justification generation         → GPT-4o-mini explanation               │
└─────────────────────────────────────────────────────────────────────────────┘

🧮 ALGORITHMIC/HARD-CODED COMPONENTS:
┌─────────────────────────────────────────────────────────────────────────────┐
│ STATISTICAL CALCULATIONS:                                                   │
│ ├─ Percentile calculations          → Python statistics library             │
│ ├─ Standard deviation               → Mathematical formula                  │
│ ├─ Quartile analysis                → Sorting + indexing                    │
│ └─ Rate distributions               → NumPy operations                      │
│                                                                             │
│ BUSINESS LOGIC:                                                             │
│ ├─ Location multipliers             → Hard-coded dictionary                 │
│ │   • San Francisco: 1.4x          → SF_MULTIPLIER = 1.4                    │
│ │   • New York: 1.3x               → NYC_MULTIPLIER = 1.3                   │
│ │   • Remote: 0.95x                → REMOTE_MULTIPLIER = 0.95               │
│ ├─ Seniority adjustments            → Hard-coded multipliers                │
│ │   • Junior: 0.8x                 → JUNIOR_MULT = 0.8                      │
│ │   • Senior: 1.3x                 → SENIOR_MULT = 1.3                      │
│ │   • Principal: 1.8x              → PRINCIPAL_MULT = 1.8                   │
│ ├─ Skill premiums                   → Conditional logic                     │
│ │   • ML/AI skills: +15%           → if 'ML' in skills: rate *= 1.15        │
│ │   • Security: +15%               → if 'Security' in skills: rate *= 1.15  │
│ └─ Industry rates                   → Base rate lookup table                │
│                                                                             │
│ CONFIDENCE SCORING:                                                         │
│ ├─ Data quantity weight (30%)       → len(data) / threshold                 │
│ ├─ Data recency weight (30%)        → days_old <= 90 ? 1 : 0                │
│ ├─ Location match weight (20%)      → exact_matches / total_data            │
│ └─ Title relevance weight (20%)     → title_overlap / search_titles         │
│                                                                             │
│ SYSTEM INFRASTRUCTURE:                                                      │
│ ├─ Message routing                  → Dictionary-based lookup               │
│ ├─ Priority queues                  → Python asyncio.PriorityQueue          │
│ ├─ Correlation tracking             → UUID generation + dict storage        │
│ └─ Workflow state management        → Dataclass + in-memory storage         │
└─────────────────────────────────────────────────────────────────────────────┘

📊 DATA SOURCES:
┌──────────────────────────────────────────────────────────────────────────────┐
│ CURRENT (DEMO):                          PRODUCTION (FUTURE):                │
│ ├─ Mock data generator               │   ├─ Job board APIs (Indeed, LinkedIn)│
│ ├─ Synthetic rate calculations       │   ├─ Salary databases (Glassdoor)     │
│ ├─ Random skill assignments          │   ├─ Company compensation data        │
│ └─ Fixed location multipliers        │   └─ Real-time market data feeds      │
└──────────────────────────────────────────────────────────────────────────────┘

⚡ PERFORMANCE CHARACTERISTICS:
┌─────────────────────────────────────────────────────────────────────────────┐
│ 🤖 LLM Calls:        ~30-40 seconds  (Network + GPU processing)             │
│ 🧮 Calculations:     ~0.1 seconds    (Local CPU processing)                 │
│ 🗄️ Vector Search:    ~0.5 seconds    (Qdrant similarity search)             │
│ 🔄 Agent Handoffs:   ~0.1 seconds    (Message bus routing)                  │
│                                                                              │
│ Total Time: ~40 seconds (dominated by LLM API calls)                         │
└──────────────────────────────────────────────────────────────────────────────┘
""")

def print_sequence_diagram():
    """Show temporal sequence of agent interactions"""
    print("""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                              SEQUENCE DIAGRAM                                 ║
║                     (Temporal Flow of Agent Interactions)                     ║
╚═══════════════════════════════════════════════════════════════════════════════╝

Time →
│
│ User          FastAPI      Orchestrator    Message      Taxonomy    Market      Rate
│               Server                       Bus          Mapper      Research    Analyzer
│   │             │             │             │             │           │           │
│   │─────────────│             │             │             │           │           │
│   │ POST Request│             │             │             │           │           │
│   │             │─────────────│             │             │           │           │
│   │             │ create_rate_│             │             │           │           │
│   │             │ card()      │             │             │           │           │
│   │             │             │─────────────│             │           │           │
│   │             │             │ process()   │             │           │           │
│   │             │             │             │─────────────│           │           │
│   │             │             │             │ task_request│           │           │
│   │             │             │             │             │           │           │
│   │             │             │             │             │───────────│           │
│   │             │             │             │             │ GPT-4 API │           │
│   │             │             │             │             │   call    │           │
│   │             │             │             │             │←──────────│           │
│   │             │             │             │             │  response │           │
│   │             │             │             │←────────────│           │           │
│   │             │             │             │task_response│           │           │
│   │             │             │             │             │           │           │
│   │             │             │             │─────────────│───────────│           │
│   │             │             │             │ task_request│           │           │
│   │             │             │             │             │           │           │
│   │             │             │             │             │           │───────────│
│   │             │             │             │             │           │ Embeddings│
│   │             │             │             │             │           │  API call │
│   │             │             │             │             │           │←──────────│
│   │             │             │             │             │           │  response │
│   │             │             │             │             │           │           │
│   │             │             │             │             │           │───────────│
│   │             │             │             │             │           │ Vector    │
│   │             │             │             │             │           │ Search    │
│   │             │             │             │             │           │←──────────│
│   │             │             │             │             │           │  results  │
│   │             │             │             │←────────────│───────────│           │
│   │             │             │             │task_response│           │           │
│   │             │             │             │             │           │           │
│   │             │             │             │─────────────│───────────│───────────│
│   │             │             │             │ task_request│           │           │
│   │             │             │             │             │           │           │
│   │             │             │             │             │           │           │───────────│
│   │             │             │             │             │           │           │ Statistics│
│   │             │             │             │             │           │           │   calc    │
│   │             │             │             │             │           │           │←──────────│
│   │             │             │             │             │           │           │           │
│   │             │             │             │             │           │           │───────────│
│   │             │             │             │             │           │           │  GPT-4    │
│   │             │             │             │             │           │           │ reasoning │
│   │             │             │             │             │           │           │←──────────│
│   │             │             │             │←────────────│───────────│───────────│           │
│   │             │             │             │task_response│           │           │           │
│   │             │             │←────────────│             │           │           │           │
│   │             │             │  compile    │             │           │           │           │
│   │             │             │  results    │             │           │           │           │
│   │             │←────────────│             │             │           │           │           │
│   │             │ rate_card   │             │             │           │           │           │
│   │←────────────│             │             │             │           │           │           │
│   │ JSON Response│            │             │             │           │           │           │
│   │             │             │             │             │           │           │           │

Timeline Breakdown:
├─ 0.0s:  Request received
├─ 0.1s:  Orchestrator initiates workflow
├─ 0.2s:  Taxonomy mapper starts (GPT-4 call begins)
├─ 15.0s: Taxonomy mapping complete
├─ 15.1s: Market researcher starts (Embeddings + Vector search)
├─ 25.0s: Market research complete  
├─ 25.1s: Rate analyzer starts (Statistics + GPT-4 reasoning)
├─ 39.5s: Rate analysis complete
├─ 39.6s: Orchestrator compiles final result
└─ 39.7s: Response returned to user

🔄 Total Processing: 39.7 seconds
🤖 LLM API Time: ~35 seconds (88% of total)
🧮 Local Processing: ~4.7 seconds (12% of total)
""")

def print_production_vs_demo():
    """Compare current demo vs production architecture"""
    print("""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                          DEMO vs PRODUCTION ARCHITECTURE                      ║
║                        (Current State vs Future State)                        ║
╚═══════════════════════════════════════════════════════════════════════════════╝

🧪 CURRENT DEMO IMPLEMENTATION:
┌─────────────────────────────────────────────────────────────────────────────┐
│ DATA SOURCES:                                                               │
│ ├─ Mock Data Generator: 50 synthetic job records                            │
│ ├─ In-Memory Qdrant: Vector database (lost on restart)                      │
│ ├─ Hard-coded multipliers: Location/seniority adjustments                   │
│ └─ Static skill mappings: Pre-defined skill sets per role                   │
│                                                                             │
│ LIMITATIONS:                                                                │
│ ├─ No real market data                                                      │
│ ├─ Limited job variations                                                   │
│ ├─ Static location coefficients                                             │
│ └─ No historical trend analysis                                             │
│                                                                             │
│ INFRASTRUCTURE:                                                             │
│ ├─ Single FastAPI server                                                    │
│ ├─ In-memory storage                                                        │
│ ├─ No caching layer                                                         │
│ └─ No monitoring/analytics                                                  │
└─────────────────────────────────────────────────────────────────────────────┘

🚀 PRODUCTION IMPLEMENTATION:
┌─────────────────────────────────────────────────────────────────────────────┐
│ DATA SOURCES:                                                               │
│ ├─ Job Board APIs: Indeed, LinkedIn, Glassdoor, Dice, AngelList             │
│ ├─ Salary Databases: Levels.fyi, PayScale, Salary.com                       │
│ ├─ Company Data: Direct partnerships, H1B visa data, SEC filings            │
│ ├─ Government Data: Bureau of Labor Statistics, O*NET                       │
│ └─ Real-time feeds: Continuous data ingestion (daily/weekly)                │
│                                                                             │
│ ENHANCED CAPABILITIES:                                                      │
│ ├─ Historical trend analysis (5+ years of data)                             │
│ ├─ Dynamic location multipliers (real estate, cost of living)               │
│ ├─ Industry-specific adjustments (fintech, biotech, etc.)                   │
│ ├─ Company size/stage multipliers (startup vs enterprise)                   │
│ ├─ Skill demand forecasting (emerging tech premiums)                        │
│ └─ Economic indicator integration (inflation, unemployment)                 │
│                                                                             │
│ INFRASTRUCTURE:                                                             │
│ ├─ Microservices architecture (containerized agents)                        │
│ ├─ Persistent data stores (PostgreSQL + Redis + S3)                         │
│ ├─ Load balancers + auto-scaling                                            │
│ ├─ Monitoring: Prometheus/Grafana + error tracking                          │
│ ├─ Rate limiting + API authentication                                       │
│ └─ CI/CD pipeline + automated testing                                       │
└─────────────────────────────────────────────────────────────────────────────┘

📊 DATA VOLUME COMPARISON:
┌─────────────────────────────────────────────────────────────────────────────┐
│                    DEMO                 │            PRODUCTION              │
├─────────────────────────────────────────┼────────────────────────────────────┤
│ Job Records:        50 synthetic        │ Job Records:     1M+ real postings │
│ Rate Data Points:   200 generated       │ Rate Data Points: 10M+ historical  │
│ Skills Database:    50 hard-coded       │ Skills Database:  10K+ extracted   │
│ Locations:          8 major cities      │ Locations:       1000+ global      │
│ Companies:          15 fictional        │ Companies:       50K+ real orgs    │
│ Update Frequency:   Manual restart      │ Update Frequency: Real-time feeds  │
│ Data Retention:     Session only        │ Data Retention:   5+ years         │
└─────────────────────────────────────────┴────────────────────────────────────┘

⚡ PERFORMANCE COMPARISON:
┌─────────────────────────────────────────────────────────────────────────────┐
│                    DEMO                 │            PRODUCTION              │
├─────────────────────────────────────────┼────────────────────────────────────┤
│ Response Time:      ~40 seconds         │ Response Time:    ~5 seconds       │
│ Concurrent Users:   1 (development)     │ Concurrent Users: 1000+            │
│ Cache Hit Rate:     0% (no caching)     │ Cache Hit Rate:   85%+             │
│ Data Freshness:     Static              │ Data Freshness:   <24 hours        │
│ Confidence Score:   40-60% (limited)    │ Confidence Score: 80-95% (robust)  │
│ API Rate Limit:     None                │ API Rate Limit:   1000/hour        │
└─────────────────────────────────────────┴────────────────────────────────────┘

🔄 MIGRATION PATH:
┌─────────────────────────────────────────────────────────────────────────────┐
│ Phase 1: Enhanced Data (Months 1-2)                                        │
│ ├─ Connect to job board APIs                                               │
│ ├─ Implement data ingestion pipeline                                       │
│ ├─ Add persistent storage (PostgreSQL)                                     │
│ └─ Historical data backfill                                                │
│                                                                            │
│ Phase 2: Performance & Scale (Months 3-4)                                  │
│ ├─ Add Redis caching layer                                                 │
│ ├─ Implement rate limiting                                                 │
│ ├─ Containerize with Docker/K8s                                            │
│ └─ Load testing & optimization                                             │
│                                                                            │
│ Phase 3: Intelligence & Analytics (Months 5-6)                             │
│ ├─ Advanced ML models for trend prediction                                 │
│ ├─ Real-time market change detection                                       │
│ ├─ Custom industry/company adjustments                                     │
│ └─ Advanced analytics dashboard                                            │
└─────────────────────────────────────────────────────────────────────────────┘
""")

def main():
    """Generate all diagrams"""
    print("Rate Card System - Architecture & Data Flow Diagrams")
    print("=" * 60)
    
    # Generate all diagrams
    print_system_architecture()
    input("\nPress Enter to continue to Data Flow Diagram...")
    
    print_data_flow_diagram()
    input("\nPress Enter to continue to AI vs Algorithmic Breakdown...")
    
    print_ai_vs_algorithmic_breakdown()
    input("\nPress Enter to continue to Sequence Diagram...")
    
    print_sequence_diagram()
    input("\nPress Enter to continue to Production vs Demo Comparison...")
    
    print_production_vs_demo()
    
    print("\n🎯 All diagrams generated successfully!")
    print("\nThese diagrams show:")
    print("• System architecture and component relationships")
    print("• Data flow through the 3-step agentic workflow")
    print("• Clear distinction between AI and algorithmic processing")
    print("• Temporal sequence of agent interactions")
    print("• Current demo limitations vs production capabilities")

if __name__ == "__main__":
    main()
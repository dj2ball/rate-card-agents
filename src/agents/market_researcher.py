"""
Market Research Agent - Searches and analyzes market rate data using RAG
"""
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import statistics
from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from agents.base_agent import BaseAgent
from rag.vector_store import RateDataRAG

logger = logging.getLogger(__name__)

class MarketResearchAgent(BaseAgent):
    """
    Agent responsible for market research and rate data collection
    """
    def __init__(self, vector_store=None):
        super().__init__(name="market_researcher")
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)
        self.vector_store = vector_store  # Use provided vector store or create new one
        
        self.analysis_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a compensation market research specialist. Analyze the provided rate data to identify:
            
            1. Market trends and patterns
            2. Key factors affecting rates (skills, experience, location)
            3. Outliers and their explanations
            4. Competitive positioning insights
            
            Focus on:
            - Rate ranges and distributions
            - Skill premiums (which skills command higher rates)
            - Location-based adjustments
            - Contract vs permanent differences
            - Recent market movements
            
            Provide actionable insights for rate card recommendations."""),
            ("human", """Analyze this market data for rate insights:
            
            Job Titles Searched: {job_titles}
            Location: {location}
            Key Skills: {skills}
            
            Rate Data Found:
            {rate_data_summary}
            
            Number of data points: {data_count}
            Date range: {date_range}
            
            Provide comprehensive market insights and factors affecting rates.""")
        ])
        
        # Location cost of living indices (relative to US average = 1.0)
        self.location_indices = {
            "San Francisco": 1.45,
            "New York": 1.35,
            "Seattle": 1.25,
            "Los Angeles": 1.20,
            "Boston": 1.25,
            "Austin": 1.05,
            "Denver": 1.10,
            "Chicago": 1.05,
            "Remote": 0.95,
            "USA": 1.00,  # Default
        }
        
    async def initialize(self):
        """Initialize the agent and vector store"""
        logger.info(f"Initializing {self.name} agent")
        if self.vector_store is None:
            self.vector_store = RateDataRAG()
            await self.vector_store.initialize()
        
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process market research request
        """
        job_titles = input_data.get('job_titles', [])
        location = input_data.get('location', '')
        skills = input_data.get('skills', [])
        request_id = input_data.get('request_id', '')
        
        logger.info(f"[{request_id}] Researching rates for {len(job_titles)} job titles in {location}")
        
        try:
            # Search for similar roles in vector store
            all_rate_data = []
            
            for job_title in job_titles[:5]:  # Limit to top 5 to avoid too many searches
                similar_roles = await self.vector_store.search_similar_roles(
                    job_title=job_title,
                    skills=skills,
                    location=location,
                    limit=15
                )
                all_rate_data.extend(similar_roles)
            
            # Deduplicate by ID
            seen_ids = set()
            unique_rate_data = []
            for item in all_rate_data:
                if item['id'] not in seen_ids:
                    seen_ids.add(item['id'])
                    unique_rate_data.append(item)
            
            logger.info(f"[{request_id}] Found {len(unique_rate_data)} unique rate data points")
            
            # Calculate statistics
            rate_statistics = self._calculate_rate_statistics(unique_rate_data)
            
            # Prepare data summary for LLM analysis
            rate_data_summary = self._prepare_rate_summary(unique_rate_data)
            
            # Get date range
            dates = [datetime.fromisoformat(d['date']) for d in unique_rate_data if 'date' in d]
            date_range = f"{min(dates).date()} to {max(dates).date()}" if dates else "Unknown"
            
            # LLM analysis of market data
            analysis_response = await self.llm.ainvoke(
                self.analysis_prompt.format(
                    job_titles=", ".join(job_titles[:3]),
                    location=location,
                    skills=", ".join(skills[:5]),
                    rate_data_summary=rate_data_summary,
                    data_count=len(unique_rate_data),
                    date_range=date_range
                )
            )
            
            # Calculate confidence score based on data quality
            confidence_score = self._calculate_confidence_score(unique_rate_data, job_titles, location)
            
            result = {
                'rate_data': unique_rate_data,
                'statistics': rate_statistics,
                'market_insights': analysis_response.content,
                'confidence_score': confidence_score,
                'data_points': len(unique_rate_data),
                'date_range': date_range,
                'location_index': self.location_indices.get(location, 1.0)
            }
            
            logger.info(f"[{request_id}] Market research completed with confidence {confidence_score:.2f}")
            
            return result
            
        except Exception as e:
            logger.error(f"[{request_id}] Error in market research: {str(e)}")
            return self._fallback_research(job_titles, location, skills)
    
    def _calculate_rate_statistics(self, rate_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate statistical measures from rate data"""
        if not rate_data:
            return {
                'min': 0, 'max': 0, 'mean': 0, 'median': 0,
                'p25': 0, 'p50': 0, 'p75': 0, 'p90': 0,
                'std_dev': 0, 'count': 0
            }
        
        rates = [float(d.get('hourly_rate', 0)) for d in rate_data if d.get('hourly_rate')]
        
        if not rates:
            return self._calculate_rate_statistics([])  # Return empty stats
        
        sorted_rates = sorted(rates)
        
        return {
            'min': min(rates),
            'max': max(rates),
            'mean': statistics.mean(rates),
            'median': statistics.median(rates),
            'p25': sorted_rates[int(len(sorted_rates) * 0.25)],
            'p50': statistics.median(rates),
            'p75': sorted_rates[int(len(sorted_rates) * 0.75)],
            'p90': sorted_rates[int(len(sorted_rates) * 0.90)] if len(sorted_rates) > 10 else sorted_rates[-1],
            'std_dev': statistics.stdev(rates) if len(rates) > 1 else 0,
            'count': len(rates)
        }
    
    def _prepare_rate_summary(self, rate_data: List[Dict[str, Any]]) -> str:
        """Prepare a summary of rate data for LLM analysis"""
        if not rate_data:
            return "No rate data available"
        
        # Group by job title
        by_title = {}
        for item in rate_data[:20]:  # Limit to prevent token overflow
            title = item.get('job_title', 'Unknown')
            if title not in by_title:
                by_title[title] = []
            by_title[title].append(item)
        
        summary_lines = []
        for title, items in list(by_title.items())[:10]:  # Top 10 titles
            rates = [float(i.get('hourly_rate', 0)) for i in items if i.get('hourly_rate')]
            if rates:
                avg_rate = statistics.mean(rates)
                summary_lines.append(
                    f"- {title}: ${avg_rate:.0f}/hr (n={len(rates)}, "
                    f"range: ${min(rates):.0f}-${max(rates):.0f})"
                )
        
        return "\n".join(summary_lines) or "No valid rate data to summarize"
    
    def _calculate_confidence_score(
        self, 
        rate_data: List[Dict[str, Any]], 
        job_titles: List[str],
        location: str
    ) -> float:
        """Calculate confidence score based on data quality and relevance"""
        score = 0.0
        
        # Factor 1: Data quantity (0-0.3)
        data_count = len(rate_data)
        if data_count >= 20:
            score += 0.3
        elif data_count >= 10:
            score += 0.2
        elif data_count >= 5:
            score += 0.1
        
        # Factor 2: Data recency (0-0.3)
        recent_data = 0
        for item in rate_data:
            try:
                date = datetime.fromisoformat(item.get('date', ''))
                days_old = (datetime.now() - date).days
                if days_old <= 90:
                    recent_data += 1
            except:
                pass
        
        recency_ratio = recent_data / max(data_count, 1)
        score += 0.3 * recency_ratio
        
        # Factor 3: Location match (0-0.2)
        location_matches = sum(
            1 for item in rate_data 
            if item.get('location', '').lower() == location.lower()
        )
        location_ratio = location_matches / max(data_count, 1)
        score += 0.2 * location_ratio
        
        # Factor 4: Title relevance (0-0.2)
        # Check how many of the found roles match our search titles
        found_titles = {item.get('job_title', '').lower() for item in rate_data}
        search_titles = {title.lower() for title in job_titles}
        
        if found_titles and search_titles:
            # Calculate overlap
            overlap = len(found_titles.intersection(search_titles))
            relevance_ratio = overlap / len(search_titles)
            score += 0.2 * relevance_ratio
        
        return min(score, 1.0)  # Cap at 1.0
    
    def _fallback_research(
        self, 
        job_titles: List[str], 
        location: str, 
        skills: List[str]
    ) -> Dict[str, Any]:
        """Fallback when vector search fails"""
        logger.warning(f"Using fallback research for {job_titles}")
        
        # Generate synthetic data based on common patterns
        base_rates = {
            "engineer": 120,
            "developer": 110,
            "scientist": 130,
            "analyst": 90,
            "manager": 140,
            "designer": 100,
            "architect": 150
        }
        
        # Find best matching base rate
        base_rate = 100  # default
        for role, rate in base_rates.items():
            if any(role in title.lower() for title in job_titles):
                base_rate = rate
                break
        
        # Apply location adjustment
        location_multiplier = self.location_indices.get(location, 1.0)
        adjusted_rate = base_rate * location_multiplier
        
        return {
            'rate_data': [],
            'statistics': {
                'min': adjusted_rate * 0.8,
                'max': adjusted_rate * 1.2,
                'mean': adjusted_rate,
                'median': adjusted_rate,
                'p25': adjusted_rate * 0.9,
                'p50': adjusted_rate,
                'p75': adjusted_rate * 1.1,
                'p90': adjusted_rate * 1.15,
                'std_dev': adjusted_rate * 0.1,
                'count': 0
            },
            'market_insights': f"Limited data available. Estimated rates based on {location} market standards.",
            'confidence_score': 0.3,
            'data_points': 0,
            'date_range': "No data",
            'location_index': location_multiplier
        }
    
    async def handle_message(self, message: Dict[str, Any]):
        """Handle incoming messages from other agents"""
        logger.info(f"[{self.name}] Received message: {message.get('message_type', 'unknown')}")
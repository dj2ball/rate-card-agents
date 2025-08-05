"""
Rate Analyzer Agent - Analyzes market data and calculates recommended rates
"""
import logging
from typing import Dict, List, Any, Tuple
import statistics
from datetime import datetime
from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

from agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class RateAnalysisOutput(BaseModel):
    """Structured output for rate analysis"""
    recommended_range: Dict[str, float] = Field(
        description="Recommended rate range with min and max"
    )
    justification: str = Field(
        description="Detailed justification for the recommendation"
    )
    key_factors: List[str] = Field(
        description="Key factors influencing the rate"
    )
    market_position: str = Field(
        description="Recommended market position (conservative/competitive/aggressive)"
    )
    confidence_level: str = Field(
        description="Confidence level (high/medium/low)"
    )

class RateAnalyzerAgent(BaseAgent):
    """
    Agent responsible for analyzing rates and providing recommendations
    """
    def __init__(self):
        super().__init__(name="rate_analyzer")
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
        self.output_parser = PydanticOutputParser(pydantic_object=RateAnalysisOutput)
        
        self.analysis_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a compensation analyst specializing in contractor rates. 
            
            Based on the market data provided, you must:
            1. Analyze rate distributions and identify patterns
            2. Consider location cost of living adjustments
            3. Account for skill scarcity and demand
            4. Factor in seniority premiums
            5. Recommend appropriate rate ranges with justification
            
            Consider these factors:
            - Market percentiles (aim for 50th-75th percentile for standard roles)
            - Skill premiums (specialized skills command 10-30% premium)
            - Location adjustments (use provided location index)
            - Seniority multipliers (Junior: 0.7x, Mid: 1.0x, Senior: 1.3x, Lead: 1.5x, Principal: 1.8x)
            - Market conditions and trends
            
            Provide clear, data-driven recommendations.
            
            {format_instructions}"""),
            ("human", """Analyze this rate data and provide recommendations:
            
            Job Profile:
            - Title: {job_title}
            - Seniority: {seniority}
            - Core Skills: {skills}
            - Job Family: {job_family}
            
            Location: {location} (Cost Index: {location_index})
            
            Market Statistics:
            - Data Points: {data_count}
            - Mean: ${mean:.2f}/hr
            - Median: ${median:.2f}/hr
            - 25th Percentile: ${p25:.2f}/hr
            - 75th Percentile: ${p75:.2f}/hr
            - 90th Percentile: ${p90:.2f}/hr
            - Std Deviation: ${std_dev:.2f}
            
            Market Insights:
            {market_insights}
            
            Data Confidence: {confidence_score:.2f}
            
            Provide rate recommendations with detailed analysis.""")
        ])
        
        # Seniority multipliers for rate calculations
        self.seniority_multipliers = {
            "entry": 0.7,
            "junior": 0.8,
            "mid": 1.0,
            "senior": 1.3,
            "lead": 1.5,
            "staff": 1.6,
            "principal": 1.8,
            "executive": 2.0
        }
        
    async def initialize(self):
        """Initialize the agent"""
        logger.info(f"Initializing {self.name} agent")
        
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process rate analysis request
        """
        market_data = input_data.get('market_data', [])
        job_profile = input_data.get('job_profile', {})
        location = input_data.get('location', '')
        request_id = input_data.get('request_id', '')
        workflow_context = input_data.get('workflow_context', {})
        
        # Extract market research results
        previous_results = workflow_context.get('previous_results', {})
        market_research = previous_results.get('market_research', {})
        
        logger.info(f"[{request_id}] Analyzing rates for {job_profile.get('standardized_title', 'Unknown')}")
        
        try:
            # Get statistics from market research
            statistics = market_research.get('statistics', {})
            
            # Calculate base rates if we have data
            if statistics.get('count', 0) > 0:
                hourly_rates = self._calculate_hourly_rates(
                    statistics, 
                    job_profile, 
                    location,
                    market_research.get('location_index', 1.0)
                )
            else:
                # Use synthetic rates if no data
                hourly_rates = self._generate_synthetic_rates(job_profile, location)
            
            # Prepare data for LLM analysis
            format_instructions = self.output_parser.get_format_instructions()
            
            analysis_prompt = self.analysis_prompt.format(
                job_title=job_profile.get('standardized_title', ''),
                seniority=job_profile.get('seniority_mapping', 'Mid'),
                skills=", ".join(job_profile.get('core_skills', [])[:5]),
                job_family=job_profile.get('job_family', 'Technology'),
                location=location,
                location_index=market_research.get('location_index', 1.0),
                data_count=statistics.get('count', 0),
                mean=statistics.get('mean', 0),
                median=statistics.get('median', 0),
                p25=statistics.get('p25', 0),
                p75=statistics.get('p75', 0),
                p90=statistics.get('p90', 0),
                std_dev=statistics.get('std_dev', 0),
                market_insights=market_research.get('market_insights', 'No insights available'),
                confidence_score=market_research.get('confidence_score', 0),
                format_instructions=format_instructions
            )
            
            # Get LLM analysis
            llm_response = await self.llm.ainvoke(analysis_prompt)
            analysis_output = self.output_parser.parse(llm_response.content)
            
            # Combine calculated rates with LLM analysis
            result = {
                'hourly_rates': hourly_rates,
                'recommended_range': analysis_output.recommended_range,
                'justification': analysis_output.justification,
                'key_factors': analysis_output.key_factors,
                'market_position': analysis_output.market_position,
                'confidence': self._determine_overall_confidence(
                    market_research.get('confidence_score', 0),
                    analysis_output.confidence_level
                ),
                'analysis_timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"[{request_id}] Rate analysis completed: ${hourly_rates['p50']}/hr median")
            
            return result
            
        except Exception as e:
            logger.error(f"[{request_id}] Error in rate analysis: {str(e)}")
            return self._fallback_analysis(job_profile, location)
    
    def _calculate_hourly_rates(
        self, 
        statistics: Dict[str, float], 
        job_profile: Dict[str, Any],
        location: str,
        location_index: float
    ) -> Dict[str, float]:
        """Calculate hourly rates based on statistics and adjustments"""
        
        # Get seniority multiplier
        seniority = job_profile.get('seniority_mapping', 'Mid').lower()
        seniority_mult = self.seniority_multipliers.get(seniority, 1.0)
        
        # Base rates from statistics
        base_rates = {
            'p25': statistics.get('p25', 100),
            'p50': statistics.get('p50', 120),
            'p75': statistics.get('p75', 140),
            'p90': statistics.get('p90', 160)
        }
        
        # Apply adjustments
        adjusted_rates = {}
        for percentile, rate in base_rates.items():
            # Apply seniority adjustment
            adjusted_rate = rate * seniority_mult
            
            # Apply skill premium if specialized skills
            skills = job_profile.get('core_skills', [])
            if any(skill.lower() in ['machine learning', 'ai', 'blockchain', 'kubernetes', 'security'] 
                   for skill in skills):
                adjusted_rate *= 1.15  # 15% premium for hot skills
            
            adjusted_rates[percentile] = round(adjusted_rate, 2)
        
        return adjusted_rates
    
    def _generate_synthetic_rates(
        self, 
        job_profile: Dict[str, Any], 
        location: str
    ) -> Dict[str, float]:
        """Generate synthetic rates when no market data available"""
        
        # Base rates by job family
        base_rates_by_family = {
            "Engineering": 120,
            "Data": 130,
            "Design": 100,
            "Product": 140,
            "Operations": 110,
            "Technology": 115  # Default
        }
        
        job_family = job_profile.get('job_family', 'Technology')
        base_rate = base_rates_by_family.get(job_family, 115)
        
        # Apply seniority
        seniority = job_profile.get('seniority_mapping', 'Mid').lower()
        seniority_mult = self.seniority_multipliers.get(seniority, 1.0)
        adjusted_base = base_rate * seniority_mult
        
        # Generate percentiles with reasonable spread
        return {
            'p25': round(adjusted_base * 0.85, 2),
            'p50': round(adjusted_base, 2),
            'p75': round(adjusted_base * 1.15, 2),
            'p90': round(adjusted_base * 1.25, 2)
        }
    
    def _determine_overall_confidence(
        self, 
        data_confidence: float, 
        llm_confidence: str
    ) -> float:
        """Determine overall confidence score"""
        
        # Map LLM confidence to numeric
        llm_confidence_map = {
            "high": 0.9,
            "medium": 0.6,
            "low": 0.3
        }
        
        llm_score = llm_confidence_map.get(llm_confidence.lower(), 0.5)
        
        # Weight data confidence more heavily (70/30)
        overall = (data_confidence * 0.7) + (llm_score * 0.3)
        
        return round(overall, 2)
    
    def _fallback_analysis(
        self, 
        job_profile: Dict[str, Any], 
        location: str
    ) -> Dict[str, Any]:
        """Fallback analysis when LLM fails"""
        logger.warning(f"Using fallback analysis for {job_profile.get('standardized_title', 'Unknown')}")
        
        # Generate basic rates
        hourly_rates = self._generate_synthetic_rates(job_profile, location)
        
        return {
            'hourly_rates': hourly_rates,
            'recommended_range': {
                'min': hourly_rates['p25'],
                'max': hourly_rates['p75']
            },
            'justification': "Rates based on industry standards for similar roles. Limited market data available.",
            'key_factors': [
                f"Seniority level: {job_profile.get('seniority_mapping', 'Unknown')}",
                f"Location: {location}",
                f"Job family: {job_profile.get('job_family', 'Technology')}"
            ],
            'market_position': "conservative",
            'confidence': 0.4,
            'analysis_timestamp': datetime.now().isoformat()
        }
    
    async def handle_message(self, message: Dict[str, Any]):
        """Handle incoming messages from other agents"""
        logger.info(f"[{self.name}] Received message: {message.get('message_type', 'unknown')}")
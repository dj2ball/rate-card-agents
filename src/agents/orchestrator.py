"""
Rate Card Orchestrator - Central coordination for multi-agent workflow
"""
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
from dataclasses import dataclass, asdict

from agents.taxonomy_mapper import TaxonomyMapperAgent
from agents.market_researcher import MarketResearchAgent
from agents.rate_analyzer import RateAnalyzerAgent
from agents.communication import AgentMessage, AgentCommunicationBus

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class WorkflowState:
    """Tracks the state of a rate card generation workflow"""
    request_id: str
    job_title: str
    location: str
    seniority: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    current_step: str = "initialized"
    errors: List[str] = None
    results: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.results is None:
            self.results = {}

class RateCardOrchestrator:
    """
    Central orchestrator managing agent workflows and communication
    """
    def __init__(self, vector_store=None):
        self.agents = {
            'taxonomy_mapper': TaxonomyMapperAgent(),
            'market_researcher': MarketResearchAgent(vector_store=vector_store),
            'rate_analyzer': RateAnalyzerAgent()
        }
        self.communication_bus = AgentCommunicationBus()
        self.active_workflows = {}
        
    async def initialize(self):
        """Initialize all agents and communication channels"""
        logger.info("Initializing Rate Card Orchestrator")
        
        # Initialize each agent
        for agent_name, agent in self.agents.items():
            await agent.initialize()
            # Register agent with communication bus
            await self.communication_bus.register_handler(
                agent_name, 
                agent.handle_message
            )
        
        # Start message processing
        asyncio.create_task(self.communication_bus.process_messages())
        
    async def process_rate_card_request(
        self, 
        job_title: str, 
        location: str, 
        seniority: str,
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main workflow orchestration for rate card generation
        """
        if request_id is None:
            request_id = f"req_{datetime.now().timestamp()}"
            
        # Initialize workflow state
        workflow_state = WorkflowState(
            request_id=request_id,
            job_title=job_title,
            location=location,
            seniority=seniority,
            started_at=datetime.now()
        )
        
        self.active_workflows[request_id] = workflow_state
        
        try:
            # Step 1: Taxonomy mapping and expansion
            logger.info(f"Starting taxonomy mapping for {job_title}")
            workflow_state.current_step = "taxonomy_mapping"
            
            taxonomy_result = await self._execute_agent_task(
                agent_name='taxonomy_mapper',
                input_data={
                    'job_title': job_title,
                    'seniority': seniority,
                    'request_id': request_id
                },
                workflow_state=workflow_state
            )
            
            workflow_state.results['taxonomy'] = taxonomy_result
            
            # Step 2: Market research with expanded titles
            logger.info(f"Starting market research for {len(taxonomy_result['expanded_titles'])} job titles")
            workflow_state.current_step = "market_research"
            
            research_result = await self._execute_agent_task(
                agent_name='market_researcher',
                input_data={
                    'job_titles': taxonomy_result['expanded_titles'],
                    'location': location,
                    'skills': taxonomy_result['core_skills'],
                    'request_id': request_id
                },
                workflow_state=workflow_state
            )
            
            workflow_state.results['market_research'] = research_result
            
            # Step 3: Rate analysis and calculation
            logger.info("Starting rate analysis")
            workflow_state.current_step = "rate_analysis"
            
            analysis_result = await self._execute_agent_task(
                agent_name='rate_analyzer',
                input_data={
                    'market_data': research_result['rate_data'],
                    'job_profile': taxonomy_result,
                    'location': location,
                    'request_id': request_id
                },
                workflow_state=workflow_state
            )
            
            workflow_state.results['analysis'] = analysis_result
            
            # Set completion time before compiling rate card
            workflow_state.completed_at = datetime.now()
            workflow_state.current_step = "completed"
            
            # Compile final rate card
            rate_card = self._compile_rate_card(workflow_state)
            
            logger.info(f"Rate card generation completed in {(workflow_state.completed_at - workflow_state.started_at).total_seconds():.2f} seconds")
            
            return rate_card
            
        except Exception as e:
            logger.error(f"Error in workflow {request_id}: {str(e)}")
            workflow_state.errors.append(str(e))
            workflow_state.current_step = "failed"
            raise
            
        finally:
            # Clean up workflow state after some time
            asyncio.create_task(self._cleanup_workflow(request_id))
    
    async def _execute_agent_task(
        self, 
        agent_name: str, 
        input_data: Dict[str, Any],
        workflow_state: WorkflowState
    ) -> Dict[str, Any]:
        """Execute a single agent task with error handling"""
        try:
            agent = self.agents[agent_name]
            
            # Add workflow context to input
            input_data['workflow_context'] = {
                'request_id': workflow_state.request_id,
                'current_step': workflow_state.current_step,
                'previous_results': workflow_state.results
            }
            
            # Execute agent task
            result = await agent.process(input_data)
            
            # Send success message to communication bus
            await self.communication_bus.send_message(
                AgentMessage(
                    sender='orchestrator',
                    recipient=agent_name,
                    message_type='task_complete',
                    payload={'result': result},
                    correlation_id=workflow_state.request_id,
                    timestamp=datetime.now().timestamp()
                )
            )
            
            return result
            
        except Exception as e:
            error_msg = f"Agent {agent_name} failed: {str(e)}"
            logger.error(error_msg)
            workflow_state.errors.append(error_msg)
            
            # Send error message to communication bus
            await self.communication_bus.send_message(
                AgentMessage(
                    sender='orchestrator',
                    recipient=agent_name,
                    message_type='error',
                    payload={'error': str(e)},
                    correlation_id=workflow_state.request_id,
                    timestamp=datetime.now().timestamp()
                )
            )
            
            raise
    
    def _compile_rate_card(self, workflow_state: WorkflowState) -> Dict[str, Any]:
        """Compile final rate card from workflow results"""
        taxonomy = workflow_state.results.get('taxonomy', {})
        research = workflow_state.results.get('market_research', {})
        analysis = workflow_state.results.get('analysis', {})
        
        return {
            'request_id': workflow_state.request_id,
            'job_title': workflow_state.job_title,
            'standardized_title': taxonomy.get('standardized_title', workflow_state.job_title),
            'location': workflow_state.location,
            'seniority': workflow_state.seniority,
            'hourly_rates': analysis.get('hourly_rates', {}),
            'recommended_range': analysis.get('recommended_range', {}),
            'confidence_score': analysis.get('confidence', 0.0),
            'market_insights': research.get('market_insights', ''),
            'similar_roles_analyzed': len(research.get('rate_data', [])),
            'core_skills': taxonomy.get('core_skills', []),
            'job_family': taxonomy.get('job_family', ''),
            'justification': analysis.get('justification', ''),
            'processing_time': (workflow_state.completed_at - workflow_state.started_at).total_seconds(),
            'generated_at': workflow_state.completed_at.isoformat()
        }
    
    async def _cleanup_workflow(self, request_id: str, delay: int = 3600):
        """Clean up workflow state after specified delay"""
        await asyncio.sleep(delay)
        if request_id in self.active_workflows:
            del self.active_workflows[request_id]
            logger.info(f"Cleaned up workflow state for {request_id}")
    
    async def get_workflow_status(self, request_id: str) -> Optional[Dict[str, Any]]:
        """Get current status of a workflow"""
        if request_id not in self.active_workflows:
            return None
            
        workflow_state = self.active_workflows[request_id]
        return {
            'request_id': request_id,
            'status': workflow_state.current_step,
            'started_at': workflow_state.started_at.isoformat(),
            'completed_at': workflow_state.completed_at.isoformat() if workflow_state.completed_at else None,
            'errors': workflow_state.errors,
            'results_available': list(workflow_state.results.keys())
        }
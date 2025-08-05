"""
Base Agent class for all agents in the system
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """
    Abstract base class for all agents
    """
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"agent.{name}")
        
    @abstractmethod
    async def initialize(self):
        """Initialize the agent (load models, connect to services, etc.)"""
        pass
        
    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process the main task for this agent"""
        pass
        
    async def handle_message(self, message: Dict[str, Any]):
        """Handle incoming messages from other agents or orchestrator"""
        self.logger.info(f"[{self.name}] Received message: {message}")
        # Default implementation - can be overridden by specific agents
        
    async def cleanup(self):
        """Cleanup resources when shutting down"""
        self.logger.info(f"[{self.name}] Cleaning up resources")
        # Default implementation - can be overridden by specific agents
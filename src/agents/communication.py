"""
Agent Communication Infrastructure
"""
import asyncio
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Callable
from datetime import datetime
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)

@dataclass
class AgentMessage:
    """Standard message format for inter-agent communication"""
    sender: str
    recipient: str
    message_type: str  # 'request', 'response', 'error', 'status'
    payload: Dict[str, Any]
    correlation_id: str
    timestamp: float = field(default_factory=lambda: datetime.now().timestamp())
    priority: int = 1  # 1=normal, 0=high, 2=low
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary"""
        return {
            'sender': self.sender,
            'recipient': self.recipient,
            'message_type': self.message_type,
            'payload': self.payload,
            'correlation_id': self.correlation_id,
            'timestamp': self.timestamp,
            'priority': self.priority
        }

class MessageQueue:
    """Priority queue for agent messages"""
    def __init__(self):
        self.queues = {
            0: asyncio.Queue(),  # High priority
            1: asyncio.Queue(),  # Normal priority
            2: asyncio.Queue()   # Low priority
        }
        
    async def put(self, message: AgentMessage):
        """Add message to appropriate priority queue"""
        priority = min(max(message.priority, 0), 2)  # Ensure valid priority
        await self.queues[priority].put(message)
        
    async def get(self) -> AgentMessage:
        """Get next message respecting priority"""
        # Check queues in priority order
        for priority in [0, 1, 2]:
            if not self.queues[priority].empty():
                return await self.queues[priority].get()
        
        # If all empty, wait on highest priority
        return await self.queues[0].get()
        
    def empty(self) -> bool:
        """Check if all queues are empty"""
        return all(q.empty() for q in self.queues.values())

class AgentCommunicationBus:
    """Message bus for agent communication with routing and monitoring"""
    def __init__(self):
        self.message_queue = MessageQueue()
        self.handlers: Dict[str, Callable] = {}
        self.message_history: Dict[str, list] = defaultdict(list)
        self.is_running = False
        self._processing_task = None
        
    async def register_handler(self, agent_id: str, handler: Callable):
        """Register a message handler for an agent"""
        self.handlers[agent_id] = handler
        logger.info(f"Registered handler for agent: {agent_id}")
        
    async def unregister_handler(self, agent_id: str):
        """Unregister a message handler"""
        if agent_id in self.handlers:
            del self.handlers[agent_id]
            logger.info(f"Unregistered handler for agent: {agent_id}")
            
    async def send_message(self, message: AgentMessage):
        """Send a message to the bus"""
        await self.message_queue.put(message)
        
        # Store in history for debugging/monitoring
        self.message_history[message.correlation_id].append(message.to_dict())
        
        logger.debug(f"Message sent: {message.sender} -> {message.recipient} "
                    f"[{message.message_type}] (correlation: {message.correlation_id})")
        
    async def broadcast_message(self, message: AgentMessage, exclude: Optional[list] = None):
        """Broadcast a message to all registered agents"""
        exclude = exclude or []
        for agent_id in self.handlers:
            if agent_id not in exclude and agent_id != message.sender:
                broadcast_msg = AgentMessage(
                    sender=message.sender,
                    recipient=agent_id,
                    message_type=message.message_type,
                    payload=message.payload,
                    correlation_id=message.correlation_id,
                    priority=message.priority
                )
                await self.send_message(broadcast_msg)
                
    async def process_messages(self):
        """Main message processing loop"""
        self.is_running = True
        logger.info("Communication bus started processing messages")
        
        while self.is_running:
            try:
                # Wait for message with timeout to allow checking is_running
                try:
                    message = await asyncio.wait_for(
                        self.message_queue.get(), 
                        timeout=1.0
                    )
                except asyncio.TimeoutError:
                    continue
                    
                # Route message to recipient
                if message.recipient in self.handlers:
                    handler = self.handlers[message.recipient]
                    
                    # Execute handler in background to avoid blocking
                    asyncio.create_task(self._execute_handler(handler, message))
                else:
                    logger.warning(f"No handler found for recipient: {message.recipient}")
                    
                    # Send error back to sender
                    if message.sender in self.handlers:
                        error_msg = AgentMessage(
                            sender="communication_bus",
                            recipient=message.sender,
                            message_type="error",
                            payload={
                                'error': f"No handler for recipient: {message.recipient}",
                                'original_message': message.to_dict()
                            },
                            correlation_id=message.correlation_id,
                            priority=0  # High priority for errors
                        )
                        await self.send_message(error_msg)
                        
            except Exception as e:
                logger.error(f"Error processing message: {str(e)}")
                
        logger.info("Communication bus stopped processing messages")
        
    async def _execute_handler(self, handler: Callable, message: AgentMessage):
        """Execute a message handler with error handling"""
        try:
            await handler(message.to_dict())
        except Exception as e:
            logger.error(f"Error in handler for {message.recipient}: {str(e)}")
            
            # Send error back to sender if possible
            if message.sender in self.handlers:
                error_msg = AgentMessage(
                    sender=message.recipient,
                    recipient=message.sender,
                    message_type="error",
                    payload={
                        'error': str(e),
                        'original_message': message.to_dict()
                    },
                    correlation_id=message.correlation_id,
                    priority=0
                )
                await self.send_message(error_msg)
                
    async def start(self):
        """Start the communication bus"""
        if not self.is_running:
            self._processing_task = asyncio.create_task(self.process_messages())
            
    async def stop(self):
        """Stop the communication bus"""
        self.is_running = False
        if self._processing_task:
            await self._processing_task
            
    def get_message_history(self, correlation_id: str) -> list:
        """Get message history for a correlation ID"""
        return self.message_history.get(correlation_id, [])
        
    def clear_old_history(self, older_than_seconds: int = 3600):
        """Clear message history older than specified seconds"""
        current_time = datetime.now().timestamp()
        
        for correlation_id in list(self.message_history.keys()):
            messages = self.message_history[correlation_id]
            if messages and (current_time - messages[-1]['timestamp']) > older_than_seconds:
                del self.message_history[correlation_id]
                
        logger.info(f"Cleared old message history. Remaining: {len(self.message_history)} conversations")
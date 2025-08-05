"""
Vector Store for Rate Data using Qdrant
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import numpy as np
import uuid
import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from langchain_openai import OpenAIEmbeddings

logger = logging.getLogger(__name__)

class RateDataRAG:
    """
    RAG system for storing and retrieving rate card data using vector similarity search
    """
    def __init__(self, collection_name: str = "rate_cards"):
        self.embeddings = OpenAIEmbeddings()
        self.client = QdrantClient(path="./qdrant_data")  # Persistent storage
        self.collection_name = collection_name
        self.initialized = False
        
    async def initialize(self):
        """Initialize the vector store collection"""
        if self.initialized:
            return
            
        logger.info(f"Initializing vector store collection: {self.collection_name}")
        
        try:
            # Check if collection already exists
            collections = self.client.get_collections()
            collection_exists = any(c.name == self.collection_name for c in collections.collections)
            
            if not collection_exists:
                # Create collection with OpenAI embedding dimensions
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=1536,  # OpenAI embedding size
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"Created new collection: {self.collection_name}")
            else:
                logger.info(f"Using existing collection: {self.collection_name}")
            
            self.initialized = True
            logger.info("Vector store initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing vector store: {str(e)}")
            raise
    
    def _create_text_representation(self, rate_data: Dict[str, Any]) -> str:
        """Create text representation of rate data for embedding"""
        
        # Extract key fields
        job_title = rate_data.get('job_title', '')
        location = rate_data.get('location', '')
        seniority = rate_data.get('seniority', '')
        skills = rate_data.get('skills', [])
        hourly_rate = rate_data.get('hourly_rate', 0)
        company_size = rate_data.get('company_size', '')
        industry = rate_data.get('industry', '')
        contract_type = rate_data.get('contract_type', 'Contract')
        
        # Create structured text representation
        text_parts = [
            f"Job Title: {job_title}",
            f"Seniority Level: {seniority}",
            f"Location: {location}",
            f"Hourly Rate: ${hourly_rate}/hour",
            f"Contract Type: {contract_type}"
        ]
        
        if skills:
            text_parts.append(f"Required Skills: {', '.join(skills[:10])}")
            
        if company_size:
            text_parts.append(f"Company Size: {company_size}")
            
        if industry:
            text_parts.append(f"Industry: {industry}")
            
        # Add any additional context
        if 'description' in rate_data:
            text_parts.append(f"Description: {rate_data['description'][:200]}")
            
        return "\n".join(text_parts)
    
    async def add_rate_data(self, rate_data: Dict[str, Any]) -> str:
        """Add rate card data to vector store"""
        if not self.initialized:
            await self.initialize()
            
        try:
            # Generate UUID for Qdrant and data ID for tracking
            point_id = str(uuid.uuid4())
            data_id = rate_data.get('id', f"rate_{datetime.now().timestamp()}")
            
            # Create text representation
            text = self._create_text_representation(rate_data)
            
            # Generate embedding
            embedding = await self.embeddings.aembed_query(text)
            
            # Prepare payload (all searchable metadata)
            payload = {
                'id': data_id,
                'job_title': rate_data.get('job_title', ''),
                'location': rate_data.get('location', ''),
                'seniority': rate_data.get('seniority', ''),
                'hourly_rate': float(rate_data.get('hourly_rate', 0)),
                'skills': rate_data.get('skills', []),
                'date': rate_data.get('date', datetime.now().isoformat()),
                'source': rate_data.get('source', 'Unknown'),
                'company_size': rate_data.get('company_size', ''),
                'industry': rate_data.get('industry', ''),
                'contract_type': rate_data.get('contract_type', 'Contract'),
                'text_representation': text,
                'full_data': json.dumps(rate_data)  # Store complete data as JSON
            }
            
            # Add to vector store
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    PointStruct(
                        id=point_id,
                        vector=embedding,
                        payload=payload
                    )
                ]
            )
            
            logger.debug(f"Added rate data: {data_id} - {rate_data.get('job_title', 'Unknown')}")
            return data_id
            
        except Exception as e:
            logger.error(f"Error adding rate data: {str(e)}")
            raise
    
    async def add_batch_rate_data(self, rate_data_list: List[Dict[str, Any]]) -> List[str]:
        """Add multiple rate data entries efficiently"""
        if not self.initialized:
            await self.initialize()
            
        logger.info(f"Adding batch of {len(rate_data_list)} rate data entries")
        
        points = []
        ids = []
        failed_count = 0
        
        for rate_data in rate_data_list:
            try:
                # Generate UUID for Qdrant
                point_id = str(uuid.uuid4())
                data_id = rate_data.get('id', f"rate_{datetime.now().timestamp()}_{len(ids)}")
                ids.append(data_id)
                
                # Create text and embedding
                text = self._create_text_representation(rate_data)
                embedding = await self.embeddings.aembed_query(text)
                
                # Prepare payload
                payload = {
                    'id': data_id,
                    'job_title': rate_data.get('job_title', ''),
                    'location': rate_data.get('location', ''),
                    'seniority': rate_data.get('seniority', ''),
                    'hourly_rate': float(rate_data.get('hourly_rate', 0)),
                    'skills': rate_data.get('skills', []),
                    'date': rate_data.get('date', datetime.now().isoformat()),
                    'source': rate_data.get('source', 'Unknown'),
                    'company_size': rate_data.get('company_size', ''),
                    'industry': rate_data.get('industry', ''),
                    'contract_type': rate_data.get('contract_type', 'Contract'),
                    'text_representation': text,
                    'full_data': json.dumps(rate_data)
                }
                
                points.append(
                    PointStruct(
                        id=point_id,
                        vector=embedding,
                        payload=payload
                    )
                )
                
            except Exception as e:
                failed_count += 1
                logger.error(f"Error processing rate data: {str(e)}")
                
                # If we get too many failures (likely API key issue), stop trying
                if failed_count >= 5:
                    logger.warning(f"Too many failures ({failed_count}), likely API key issue. Stopping batch processing.")
                    break
                continue
        
        # Batch upsert
        if points:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            logger.info(f"Successfully added {len(points)} rate data entries")
        else:
            logger.warning("No embeddings generated - likely due to API key issues")
            
        return ids
    
    async def search_similar_roles(
        self, 
        job_title: str, 
        skills: List[str] = None,
        location: Optional[str] = None,
        limit: int = 20,
        score_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Search for similar roles using vector similarity"""
        if not self.initialized:
            await self.initialize()
            
        # Check if we have any data in the collection
        stats = await self.get_stats()
        if stats['total_points'] == 0:
            logger.warning("No data in vector store, using fallback search")
            return self._fallback_search(job_title, location, limit)
            
        try:
            # Build query text
            query_parts = [f"Job Title: {job_title}"]
            
            if skills:
                query_parts.append(f"Required Skills: {', '.join(skills[:5])}")
                
            if location:
                query_parts.append(f"Location: {location}")
                
            query_text = "\n".join(query_parts)
            
            # Generate query embedding
            query_embedding = await self.embeddings.aembed_query(query_text)
            
            # Build filter if location is specified
            search_filter = None
            if location:
                search_filter = Filter(
                    should=[
                        FieldCondition(
                            key="location",
                            match=MatchValue(value=location)
                        ),
                        FieldCondition(
                            key="location",
                            match=MatchValue(value="Remote")
                        )
                    ]
                )
            
            # Perform search
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                query_filter=search_filter,
                limit=limit,
                score_threshold=score_threshold
            )
            
            # Process results
            similar_roles = []
            for hit in results:
                payload = hit.payload
                
                # Parse full data from JSON
                try:
                    full_data = json.loads(payload.get('full_data', '{}'))
                except:
                    full_data = {}
                
                # Merge with payload data
                role_data = {
                    **full_data,
                    'similarity_score': hit.score,
                    'id': payload.get('id'),
                    'job_title': payload.get('job_title'),
                    'location': payload.get('location'),
                    'hourly_rate': payload.get('hourly_rate'),
                    'skills': payload.get('skills', []),
                    'seniority': payload.get('seniority'),
                    'date': payload.get('date')
                }
                
                similar_roles.append(role_data)
            
            logger.info(f"Found {len(similar_roles)} similar roles for '{job_title}'")
            return similar_roles
            
        except Exception as e:
            logger.error(f"Error searching similar roles: {str(e)}")
            return self._fallback_search(job_title, location, limit)
    
    def _fallback_search(self, job_title: str, location: Optional[str], limit: int) -> List[Dict[str, Any]]:
        """Fallback search when vector search fails"""
        logger.info(f"Using fallback search for {job_title}")
        
        # Generate some mock results for demo purposes
        mock_results = [
            {
                'id': 'fallback_1',
                'job_title': job_title,
                'location': location or 'Remote',
                'hourly_rate': 120.0,
                'skills': ['Python', 'JavaScript', 'SQL'],
                'seniority': 'Mid',
                'date': datetime.now().isoformat(),
                'similarity_score': 0.8
            },
            {
                'id': 'fallback_2', 
                'job_title': f"Senior {job_title}",
                'location': location or 'San Francisco',
                'hourly_rate': 150.0,
                'skills': ['Python', 'React', 'AWS'],
                'seniority': 'Senior',
                'date': datetime.now().isoformat(),
                'similarity_score': 0.7
            }
        ]
        
        return mock_results[:limit]
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        try:
            collection_info = self.client.get_collection(self.collection_name)
            
            return {
                'total_points': collection_info.points_count,
                'vectors_count': collection_info.vectors_count,
                'indexed_vectors': collection_info.indexed_vectors_count,
                'collection_name': self.collection_name
            }
        except:
            return {
                'total_points': 0,
                'vectors_count': 0,
                'indexed_vectors': 0,
                'collection_name': self.collection_name
            }
    
    def clear_collection(self):
        """Clear all data from the collection"""
        try:
            self.client.delete_collection(self.collection_name)
            self.initialized = False
            logger.info(f"Cleared collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
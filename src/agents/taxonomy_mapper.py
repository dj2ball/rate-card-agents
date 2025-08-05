"""
Taxonomy Mapper Agent - Standardizes and expands job titles using LLM
"""
import json
import logging
from typing import Dict, List, Any
from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

from agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class TaxonomyOutput(BaseModel):
    """Structured output for taxonomy mapping"""
    standardized_title: str = Field(description="Industry standard job title")
    expanded_titles: List[str] = Field(description="5-10 similar job titles")
    core_skills: List[str] = Field(description="Core technical and soft skills")
    seniority_mapping: str = Field(description="Standardized seniority level")
    job_family: str = Field(description="Job family/category")
    confidence_score: float = Field(description="Confidence in the mapping (0-1)")

class TaxonomyMapperAgent(BaseAgent):
    """
    Agent responsible for job title standardization and expansion
    """
    def __init__(self):
        super().__init__(name="taxonomy_mapper")
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
        self.output_parser = PydanticOutputParser(pydantic_object=TaxonomyOutput)
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a job taxonomy expert specializing in tech industry roles. Your role is to:
            1. Standardize job titles to industry standards
            2. Identify similar/related job titles that companies commonly use
            3. Extract core skills and competencies typically required
            4. Map seniority levels accurately to: Entry, Mid, Senior, Lead, Principal, Executive
            5. Categorize into job families: Engineering, Data, Design, Product, Operations, etc.
            
            Be comprehensive but realistic. Focus on titles actually used in the market.
            
            {format_instructions}"""),
            ("human", """Analyze this job title and provide comprehensive taxonomy mapping:
            
            Job Title: {job_title}
            Seniority: {seniority}
            
            Consider variations, abbreviations, and industry-specific terminology.""")
        ])
        
        # Skill mappings for common roles (fallback data)
        self.skill_mappings = {
            "software engineer": ["Python", "JavaScript", "Git", "SQL", "REST APIs", "Agile", "Testing"],
            "data scientist": ["Python", "R", "Machine Learning", "Statistics", "SQL", "TensorFlow", "Data Visualization"],
            "devops engineer": ["AWS", "Docker", "Kubernetes", "CI/CD", "Terraform", "Linux", "Monitoring"],
            "product manager": ["Product Strategy", "User Research", "Analytics", "Roadmapping", "Stakeholder Management"],
            "ui/ux designer": ["Figma", "User Research", "Prototyping", "Design Systems", "HTML/CSS", "User Testing"]
        }
        
    async def initialize(self):
        """Initialize the agent"""
        logger.info(f"Initializing {self.name} agent")
        # Could load taxonomy database or models here
        
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process job title for taxonomy mapping
        """
        job_title = input_data.get('job_title', '')
        seniority = input_data.get('seniority', '')
        request_id = input_data.get('request_id', '')
        
        logger.info(f"[{request_id}] Processing taxonomy for: {job_title}")
        
        try:
            # Prepare the prompt with format instructions
            format_instructions = self.output_parser.get_format_instructions()
            
            prompt_value = self.prompt.format_prompt(
                job_title=job_title,
                seniority=seniority,
                format_instructions=format_instructions
            )
            
            # Get LLM response
            response = await self.llm.ainvoke(prompt_value.to_messages())
            
            # Parse the response
            taxonomy_result = self.output_parser.parse(response.content)
            
            # Validate and enhance the result
            result = self._validate_and_enhance(taxonomy_result, job_title)
            
            logger.info(f"[{request_id}] Taxonomy mapping completed with {len(result['expanded_titles'])} variations")
            
            return result
            
        except Exception as e:
            logger.error(f"[{request_id}] Error in taxonomy mapping: {str(e)}")
            # Fallback to basic mapping
            return self._fallback_mapping(job_title, seniority)
    
    def _validate_and_enhance(self, taxonomy_result: TaxonomyOutput, original_title: str) -> Dict[str, Any]:
        """Validate and enhance the LLM output"""
        result = taxonomy_result.dict()
        
        # Ensure original title is included in expanded titles
        if original_title not in result['expanded_titles']:
            result['expanded_titles'].insert(0, original_title)
        
        # Ensure we have at least 5 expanded titles
        if len(result['expanded_titles']) < 5:
            # Add variations
            base_title = result['standardized_title'].lower()
            for role_type in self.skill_mappings.keys():
                if role_type in base_title and role_type not in [t.lower() for t in result['expanded_titles']]:
                    result['expanded_titles'].append(role_type.title())
        
        # Deduplicate while preserving order
        seen = set()
        result['expanded_titles'] = [
            x for x in result['expanded_titles'] 
            if not (x.lower() in seen or seen.add(x.lower()))
        ]
        
        # Limit to 10 titles
        result['expanded_titles'] = result['expanded_titles'][:10]
        
        # Ensure skills are present
        if not result['core_skills']:
            # Try to infer from job family
            for role, skills in self.skill_mappings.items():
                if role in result['standardized_title'].lower():
                    result['core_skills'] = skills[:7]
                    break
        
        return result
    
    def _fallback_mapping(self, job_title: str, seniority: str) -> Dict[str, Any]:
        """Fallback mapping when LLM fails"""
        logger.warning(f"Using fallback mapping for {job_title}")
        
        # Simple standardization
        standardized = job_title.strip().title()
        
        # Generate basic variations
        variations = [
            job_title,
            standardized,
            standardized.replace("Sr.", "Senior"),
            standardized.replace("Jr.", "Junior"),
        ]
        
        # Try to determine job family
        job_family = "Technology"  # Default
        if any(word in job_title.lower() for word in ["engineer", "developer", "architect"]):
            job_family = "Engineering"
        elif any(word in job_title.lower() for word in ["data", "analyst", "scientist"]):
            job_family = "Data"
        elif any(word in job_title.lower() for word in ["product", "manager", "owner"]):
            job_family = "Product"
        elif any(word in job_title.lower() for word in ["design", "ux", "ui"]):
            job_family = "Design"
        
        # Get default skills
        skills = []
        for role, role_skills in self.skill_mappings.items():
            if role in job_title.lower():
                skills = role_skills[:5]
                break
        
        return {
            'standardized_title': standardized,
            'expanded_titles': list(set(variations))[:5],
            'core_skills': skills or ["Communication", "Problem Solving", "Teamwork"],
            'seniority_mapping': seniority or "Mid",
            'job_family': job_family,
            'confidence_score': 0.5
        }
    
    async def handle_message(self, message: Dict[str, Any]):
        """Handle incoming messages from other agents"""
        logger.info(f"[{self.name}] Received message: {message.get('message_type', 'unknown')}")
        # Implement any specific message handling logic here
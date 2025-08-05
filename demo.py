"""
Demo script for the Rate Card Generation System
"""
import asyncio
import aiohttp
import json
import sys
from typing import Dict, Any

# API base URL
BASE_URL = "http://localhost:8000"

async def check_health():
    """Check if the API is running"""
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{BASE_URL}/health") as resp:
                if resp.status == 200:
                    data = await resp.json()
                    print("✓ API is healthy")
                    print(f"  Services: {data['services']}")
                    return True
        except aiohttp.ClientError:
            print("✗ API is not running. Start with: python src/main.py")
            return False

async def generate_rate_card(job_title: str, location: str, seniority: str):
    """Generate a rate card with process flow visualization"""
    print(f"\n{'='*80}")
    print(f"🚀 GENERATING RATE CARD: {job_title}")
    print(f"   Location: {location} | Seniority: {seniority}")
    print(f"{'='*80}")
    
    print("\n🔄 MULTI-AGENT WORKFLOW INITIATED")
    print("   ├─ Orchestrator Agent: Coordinating workflow...")
    print("   ├─ Message Bus: Routing agent communications...")
    print("   └─ Starting 3-step agentic process...\n")
    
    payload = {
        "job_title": job_title,
        "location": location,
        "seniority": seniority
    }
    
    print("📡 API CALL: Sending request to multi-agent system...")
    start_time = asyncio.get_event_loop().time()
    
    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{BASE_URL}/generate-rate-card",
            json=payload
        ) as resp:
            end_time = asyncio.get_event_loop().time()
            
            if resp.status == 200:
                data = await resp.json()
                print(f"✅ REQUEST COMPLETED in {end_time - start_time:.1f}s")
                print_rate_card_with_process(data)
            else:
                print(f"❌ Error: {resp.status}")
                print(await resp.text())

def print_rate_card_with_process(data: Dict[str, Any]):
    """Print rate card with detailed process breakdown"""
    
    print(f"\n🎯 AGENT WORKFLOW BREAKDOWN:")
    print(f"{'─'*80}")
    
    # Step 1: Taxonomy Mapping
    print(f"\n🤖 STEP 1: TAXONOMY MAPPER AGENT")
    print(f"   Process: LLM-powered job title analysis")
    print(f"   Input: '{data['job_title']}' → GPT-4 API call")
    print(f"   🔍 LLM Analysis Results:")
    print(f"     • Standardized Title: {data['standardized_title']}")
    print(f"     • Job Family: {data['job_family']} (LLM classified)")
    print(f"     • Core Skills: {', '.join(data['core_skills'][:3])}... (LLM extracted)")
    
    # Step 2: Market Research  
    print(f"\n🔍 STEP 2: MARKET RESEARCHER AGENT")
    print(f"   Process: Vector similarity search + statistical analysis")
    print(f"   Input: Expanded job titles → OpenAI Embeddings → Qdrant Vector DB")
    print(f"   📊 Search Results:")
    print(f"     • Similar Roles Found: {data['similar_roles_analyzed']} (vector search)")
    print(f"     • Rate Data Source: Mock generated (🧪 DEMO) | Real: Job board APIs/DB")
    print(f"     • Location Filter: {data['location']} (hard-coded multipliers)")
    print(f"     • Data Confidence: {data['confidence_score']:.1%} (🧮 algorithmic score)")
    
    # Step 3: Rate Analysis
    print(f"\n📊 STEP 3: RATE ANALYZER AGENT")  
    print(f"   Process: Statistical calculations + LLM reasoning")
    rates = data['hourly_rates']
    print(f"   🧮 Statistical Calculations (hard-coded algorithms):")
    print(f"     • P25: ${rates['p25']:.2f}/hr | P50: ${rates['p50']:.2f}/hr")
    print(f"     • P75: ${rates['p75']:.2f}/hr | P90: ${rates['p90']:.2f}/hr")
    
    rec = data['recommended_range']
    print(f"   🤖 LLM Reasoning (GPT-4 analysis):")
    print(f"     • Recommended Range: ${rec['min']:.2f} - ${rec['max']:.2f}/hr")
    
    # Final Assembly
    print(f"\n🎭 ORCHESTRATOR AGENT: Final Assembly")
    print(f"   Process: Workflow coordination + result compilation")
    print(f"   ⚡ Total Processing Time: {data['processing_time']:.1f}s")
    print(f"   🔗 Agent Handoffs: Taxonomy → Research → Analysis → Final Card")
    
    print(f"\n{'═'*80}")
    print(f"📋 FINAL RATE CARD GENERATED")
    print(f"{'═'*80}")
    print(f"Request ID: {data['request_id']}")
    
    print(f"\n💼 JOB PROFILE:")
    print(f"   Original: {data['job_title']}")
    print(f"   Standardized: {data['standardized_title']} (🤖 LLM)")
    print(f"   Family: {data['job_family']} (🤖 LLM)")
    print(f"   Location: {data['location']}")
    
    print(f"\n💰 MARKET RATES (🧮 Calculated):")
    print(f"   25th: ${rates['p25']:>7.2f}/hr    50th: ${rates['p50']:>7.2f}/hr")
    print(f"   75th: ${rates['p75']:>7.2f}/hr    90th: ${rates['p90']:>7.2f}/hr")
    
    print(f"\n✅ RECOMMENDATION (🤖 LLM + 🧮 Stats):")
    print(f"   Range: ${rec['min']:.2f} - ${rec['max']:.2f}/hr")
    if 'target' in rec:
        print(f"   Target: ${rec['target']:.2f}/hr")
    
    print(f"\n🎯 SKILLS (🤖 LLM Extracted):")
    for i, skill in enumerate(data['core_skills'][:5], 1):
        print(f"   {i}. {skill}")
    
    print(f"\n📈 CONFIDENCE METRICS (🧮 Algorithmic Calculation):")
    print(f"   Overall Score: {data['confidence_score']:.1%}")
    print(f"   • Data Quantity (30%): {data['similar_roles_analyzed']} roles found")
    print(f"   • Data Recency (30%): Based on posting dates")
    print(f"   • Location Match (20%): Geographic relevance")
    print(f"   • Title Relevance (20%): Job title similarity")
    
    print(f"\n🧠 AI REASONING:")
    justification = data['justification']
    if len(justification) > 300:
        print(f"   {justification[:300]}...")
    else:
        print(f"   {justification}")
    
    print(f"\n{'─'*80}")
    print(f"🏁 Process Complete: {data['processing_time']:.1f}s total | Generated: {data['generated_at'][:19]}")

def print_rate_card(data: Dict[str, Any]):
    """Legacy function - keeping for backwards compatibility"""
    print_rate_card_with_process(data)

async def search_rates(job_title: str, location: str = None):
    """Search for similar rates"""
    print(f"\n🔍 Searching rates for: {job_title}")
    if location:
        print(f"   Location filter: {location}")
    
    params = {"job_title": job_title, "limit": 10}
    if location:
        params["location"] = location
    
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{BASE_URL}/search-rates",
            params=params
        ) as resp:
            if resp.status == 200:
                data = await resp.json()
                print(f"\nFound {data['count']} similar roles:")
                for i, role in enumerate(data['results'][:5], 1):
                    print(f"{i}. {role['job_title']} - {role['location']} - ${role['hourly_rate']}/hr")

async def run_demo():
    """Run demo scenarios"""
    # Check health first
    if not await check_health():
        return
    
    print("\n" + "="*60)
    print("AI-POWERED RATE CARD GENERATION DEMO")
    print("="*60)
    
    # Demo 1: Standard Software Engineer
    await generate_rate_card(
        "Senior Software Engineer",
        "San Francisco",
        "Senior"
    )
    
    await asyncio.sleep(1)
    
    # Demo 2: Emerging Role
    await generate_rate_card(
        "AI Prompt Engineer",
        "Remote",
        "Mid"
    )
    
    await asyncio.sleep(1)
    
    # Demo 3: Data Role with Location Comparison
    await generate_rate_card(
        "Data Scientist",
        "New York",
        "Senior"
    )
    
    # Search example
    await search_rates("Machine Learning Engineer", "Seattle")
    
    print("\n✨ Demo completed!")

async def interactive_mode():
    """Interactive mode for custom queries"""
    if not await check_health():
        return
    
    print("\n🚀 INTERACTIVE MODE")
    print("Enter 'quit' to exit\n")
    
    while True:
        print("\n" + "-"*40)
        job_title = input("Job Title: ").strip()
        if job_title.lower() == 'quit':
            break
            
        location = input("Location: ").strip()
        if location.lower() == 'quit':
            break
            
        seniority = input("Seniority (Junior/Mid/Senior/Lead/Principal): ").strip()
        if seniority.lower() == 'quit':
            break
            
        await generate_rate_card(job_title, location, seniority)

def main():
    """Main entry point"""
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        asyncio.run(interactive_mode())
    else:
        asyncio.run(run_demo())

if __name__ == "__main__":
    main()
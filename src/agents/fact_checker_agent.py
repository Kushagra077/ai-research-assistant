"""Fact Checker Agent - Validates claims and information accuracy."""
from typing import Dict, List
from langchain_core.messages import HumanMessage
from src.config import settings
from src.utils.llm_manager import LLMManager
import json


class FactCheckerAgent:
    """Agent responsible for fact-checking and validating information."""
    
    def __init__(self, vector_store):
        self.llm_manager = LLMManager(settings)
        self.vector_store = vector_store
    
    def extract_claims(self, content_list: List[Dict]) -> List[Dict]:
        """Extract factual claims from research content."""
        if not content_list:
            return []
        
        # Combine content for analysis
        combined_text = "\n\n---\n\n".join([
            f"Source: {c.get('title', 'Unknown')}\nURL: {c.get('url', '')}\n{c.get('content', '')[:2000]}"
            for c in content_list[:5]
        ])
        
        prompt = f"""You are a fact-checking expert. Analyze the following research content and extract the key factual claims.

Research Content:
{combined_text}

Extract 5-10 of the most important factual claims. For each claim, provide:
1. The claim itself (concise statement)
2. The source URL
3. Why this claim is important

Return as JSON array with format:
[
  {{
    "claim": "The factual statement",
    "source_url": "URL where found",
    "importance": "Why this matters"
  }}
]

Return ONLY valid JSON, nothing else."""
        
        try:
            response = self.llm_manager.invoke_with_fallback([HumanMessage(content=prompt)])
            content = response.content.strip()
            
            # Use sanitized JSON parsing
            from src.utils.llm_manager import LLMManager
            claims = LLMManager.extract_and_parse_json(content)
            return claims if isinstance(claims, list) else []
        except Exception as e:
            print(f"Error extracting claims: {e}")
            return []
    
    def verify_claim(self, claim: Dict, all_content: List[Dict], run_id: str) -> Dict:
        """Check a claim against passages retrieved from the other sources."""
        
        source_url = claim.get('source_url', '')
        relevant_snippets = []
        # Without a known origin page we cannot say what counts as a second source.
        if source_url in {c.get('url', '') for c in all_content}:
            relevant_snippets = [
                {'title': hit['title'], 'url': hit['url'], 'snippet': hit['content']}
                for hit in self.vector_store.search(
                    claim.get('claim', ''), run_id, n_results=3, exclude_url=source_url
                )
            ]
        
        if not relevant_snippets:
            return {
                'claim': claim.get('claim', ''),
                'source_url': source_url,
                'verified': False,
                'confidence': 0.3,
                'evidence': [],
                'notes': 'No second source to check this claim against'
            }
        
        snippets_text = "\n\n".join([
            f"Source {i+1}: {s['title']}\nURL: {s['url']}\n{s['snippet']}"
            for i, s in enumerate(relevant_snippets)
        ])
        
        prompt = f"""You are a fact-checker. Verify the following claim using the provided sources.

CLAIM: {claim.get('claim', '')}

SOURCES:
{snippets_text}

Analyze and provide:
1. Is the claim supported by these sources? (true/false)
2. Confidence level (0.0 to 1.0)
3. Brief verification notes

Return as JSON:
{{
  "verified": true/false,
  "confidence": 0.0-1.0,
  "notes": "Verification reasoning"
}}

Return ONLY valid JSON."""
        
        try:
            response = self.llm_manager.invoke_with_fallback([HumanMessage(content=prompt)])
            content = response.content.strip()
            
            # Use sanitized JSON parsing
            from src.utils.llm_manager import LLMManager
            result = LLMManager.extract_and_parse_json(content)
            result['claim'] = claim.get('claim', '')
            result['source_url'] = source_url
            result['evidence'] = list(dict.fromkeys(s['url'] for s in relevant_snippets))
            
            return result
        except Exception as e:
            print(f"Error verifying claim: {e}")
            return {
                'claim': claim.get('claim', ''),
                'verified': False,
                'confidence': 0.5,
                'evidence': [s['url'] for s in relevant_snippets],
                'notes': f'Verification error: {str(e)}'
            }
    
    def run(self, state: Dict) -> Dict:
        """Main execution method for fact checking."""
        if not settings.enable_fact_checking:
            print("\n✓ Fact checking disabled, skipping...")
            state['verified_facts'] = state.get('extracted_facts', [])
            state['status'] = 'writing'
            return state
        
        print(f"\n🔎 Fact Checker Agent: Validating information")
        
        raw_content = state.get('raw_content', [])
        
        if not raw_content:
            print("⚠️  No content to fact-check")
            state['verified_facts'] = []
            state['status'] = 'writing'
            return state
        
        # Extract claims (limit based on depth to save tokens)
        max_claims = {"basic": 3, "detailed": 5, "comprehensive": 8}
        claims = self.extract_claims(raw_content)
        claims = claims[:max_claims.get(state.get('research_depth', 'detailed'), 5)]
        print(f"📋 Extracted {len(claims)} claims for verification")
        
        # Verify each claim with batching consideration
        verified_results = []
        for i, claim in enumerate(claims):
            print(f"  Verifying claim {i+1}/{len(claims)}...")
            result = self.verify_claim(claim, raw_content, state.get('run_id', ''))
            verified_results.append(result)
            # Note: Rate limiting delay is now handled by LLMManager
        
        # Filter for high-confidence verified facts
        high_confidence = [
            r for r in verified_results 
            if r.get('verified') and r.get('confidence', 0) > 0.6
        ]
        
        print(f"✅ Verified {len(high_confidence)} high-confidence facts")
        
        state['extracted_facts'] = claims
        state['fact_check_results'] = verified_results
        state['verified_facts'] = high_confidence
        state['status'] = 'writing'
        
        return state

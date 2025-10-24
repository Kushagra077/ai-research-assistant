"""Research Agent - Responsible for gathering information from multiple sources."""
from typing import Dict, List
from langchain_core.messages import HumanMessage, SystemMessage
from src.tools.web_tools import WebSearchTool, ContentExtractor
from src.tools.vector_store import VectorStoreManager
from src.config import settings
from src.utils.llm_manager import LLMManager
import json


class ResearchAgent:
    """Agent responsible for researching topics and gathering information."""
    
    def __init__(self):
        self.llm_manager = LLMManager(settings)
        self.search_tool = WebSearchTool(tavily_api_key=settings.tavily_api_key)
        self.content_extractor = ContentExtractor()
        self.vector_store = VectorStoreManager(settings.chroma_persist_directory)
        self.vector_store.initialize_collection()
    
    def generate_search_queries(self, topic: str, depth: str = "detailed") -> List[str]:
        """Generate multiple search queries for comprehensive research."""
        
        query_counts = {
            "basic": 2,
            "detailed": 3,
            "comprehensive": 5
        }
        
        num_queries = query_counts.get(depth, 3)
        
        prompt = f"""You are a research expert. Generate {num_queries} diverse and specific search queries to thoroughly research the following topic:

Topic: {topic}

Generate queries that cover:
1. Core concepts and definitions
2. Recent developments and news
3. Expert perspectives and analysis
4. Data and statistics
5. Practical applications
6. Controversies or debates (if applicable)

Return ONLY a JSON array of search query strings, nothing else.
Example format: ["query 1", "query 2", "query 3"]
"""
        
        try:
            response = self.llm_manager.invoke_with_fallback([HumanMessage(content=prompt)])
            content = response.content.strip()
            
            # Use sanitized JSON parsing
            from src.utils.llm_manager import LLMManager
            queries = LLMManager.extract_and_parse_json(content)
            return queries if isinstance(queries, list) else [topic]
        except Exception as e:
            print(f"Error generating queries: {e}")
            # Fallback queries
            return [
                topic,
                f"{topic} latest news",
                f"{topic} expert analysis",
                f"{topic} statistics and data"
            ]
    
    def search_and_gather(self, queries: List[str], max_sources: int = 5) -> List[Dict]:
        """Execute searches and gather initial results."""
        all_results = []
        seen_urls = set()
        
        for query in queries:
            results = self.search_tool.search(query, max_results=max_sources)
            
            for result in results:
                url = result.get('url', '')
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    all_results.append(result)
        
        return all_results
    
    def extract_content_from_sources(self, search_results: List[Dict], depth: str = "detailed") -> List[Dict]:
        """Extract full content from search result URLs."""
        extracted_content = []
        content_limit = self.llm_manager.get_content_limit(depth)
        
        for result in search_results[:settings.max_sources_per_query]:
            url = result.get('url', '')
            if not url:
                continue
            
            print(f"Extracting content from: {url}")
            content_data = self.content_extractor.extract_content(url)
            
            if content_data.get('success') and content_data.get('content'):
                # Truncate content based on research depth
                content = content_data['content'][:content_limit]
                
                extracted_content.append({
                    'url': url,
                    'title': result.get('title', ''),
                    'content': content,
                    'snippet': result.get('snippet', ''),
                    'word_count': len(content.split()),
                    'extracted_at': content_data.get('extracted_at', ''),
                    'truncated': len(content_data['content']) > content_limit
                })
        
        return extracted_content
    
    def store_in_vector_db(self, content_list: List[Dict]) -> bool:
        """Store extracted content in vector database for RAG."""
        if not content_list:
            return False
        
        documents = []
        for content in content_list:
            documents.append({
                'content': content['content'],
                'url': content['url'],
                'title': content['title'],
                'metadata': {
                    'word_count': content.get('word_count', 0),
                    'snippet': content.get('snippet', '')
                }
            })
        
        return self.vector_store.add_documents(documents)
    
    def retrieve_relevant_content(self, query: str, n_results: int = 5) -> List[Dict]:
        """Retrieve relevant content from vector database."""
        return self.vector_store.search(query, n_results)
    
    def run(self, state: Dict) -> Dict:
        """Main execution method for the research agent."""
        topic = state.get('topic', '')
        depth = state.get('research_depth', 'detailed')
        
        print(f"\n🔍 Research Agent: Starting research on '{topic}'")
        
        # Generate search queries
        queries = self.generate_search_queries(topic, depth)
        print(f"📝 Generated {len(queries)} search queries")
        
        # Search and gather results
        search_results = self.search_and_gather(queries)
        print(f"🔎 Found {len(search_results)} unique sources")
        
        # Extract content from sources
        extracted_content = self.extract_content_from_sources(search_results, depth)
        print(f"📄 Successfully extracted content from {len(extracted_content)} sources")
        print(f"📊 Token budget for {depth}: ~{self.llm_manager.get_token_limit(depth)} tokens")
        
        # Store in vector database
        if extracted_content:
            self.store_in_vector_db(extracted_content)
            print(f"💾 Stored content in vector database")
        
        # Update state
        state['search_queries'] = queries
        state['search_results'] = search_results
        state['raw_content'] = extracted_content
        state['status'] = 'processing'
        
        return state

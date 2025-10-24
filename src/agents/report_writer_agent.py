"""Report Writer Agent - Generates comprehensive research reports."""
from typing import Dict, List
from langchain_core.messages import HumanMessage
from src.config import settings
from src.utils.llm_manager import LLMManager
from datetime import datetime
import json


class ReportWriterAgent:
    """Agent responsible for writing comprehensive research reports."""
    
    def __init__(self):
        self.llm_manager = LLMManager(settings)
    
    def generate_outline(self, topic: str, content_summary: str) -> List[Dict]:
        """Generate a report outline based on the research."""
        
        prompt = f"""You are an expert report writer. Create a detailed outline for a research report on the following topic.

Topic: {topic}

Research Summary:
{content_summary}

Create a structured outline with 4-6 main sections. Each section should have:
- A clear title
- 2-4 key points to cover
- Suggested subsections (if needed)

Return as JSON array:
[
  {{
    "section_number": 1,
    "title": "Section Title",
    "key_points": ["point 1", "point 2"],
    "subsections": ["subsection 1", "subsection 2"]
  }}
]

Return ONLY valid JSON."""
        
        try:
            response = self.llm_manager.invoke_with_fallback([HumanMessage(content=prompt)])
            content = response.content.strip()
            
            # Use sanitized JSON parsing
            from src.utils.llm_manager import LLMManager
            outline = LLMManager.extract_and_parse_json(content)
            return outline if isinstance(outline, list) else []
        except Exception as e:
            print(f"Error generating outline: {e}")
            return [
                {"section_number": 1, "title": "Introduction", "key_points": [], "subsections": []},
                {"section_number": 2, "title": "Main Findings", "key_points": [], "subsections": []},
                {"section_number": 3, "title": "Analysis", "key_points": [], "subsections": []},
                {"section_number": 4, "title": "Conclusion", "key_points": [], "subsections": []}
            ]
    
    def write_section(self, section: Dict, relevant_content: List[Dict], 
                     verified_facts: List[Dict], all_sources: List[Dict]) -> str:
        """Write a single section of the report."""
        
        # Prepare content for this section
        content_text = "\n\n".join([
            f"Source: {c.get('title', 'Unknown')}\n{c.get('content', '')[:1000]}"
            for c in relevant_content[:3]
        ])
        
        facts_text = "\n".join([
            f"- {f.get('claim', '')}"
            for f in verified_facts[:5]
        ])
        
        prompt = f"""You are writing a section for a research report. Use the provided information to write comprehensive, well-structured content.

SECTION TO WRITE:
Title: {section.get('title', '')}
Key Points to Cover: {', '.join(section.get('key_points', []))}

VERIFIED FACTS:
{facts_text}

RESEARCH CONTENT:
{content_text}

Write a detailed section (300-500 words) that:
1. Addresses the key points
2. Uses the verified facts and research content
3. Is well-structured with clear paragraphs
4. Maintains an objective, informative tone
5. Includes inline references like [1], [2] for sources

Write the section content only, no title (title will be added separately).
"""
        
        try:
            response = self.llm_manager.invoke_with_fallback([HumanMessage(content=prompt)])
            return response.content.strip()
        except Exception as e:
            print(f"Error writing section: {e}")
            return f"Error generating content for section: {section.get('title', 'Unknown')}"
    
    def generate_executive_summary(self, topic: str, all_content: List[Dict]) -> str:
        """Generate an executive summary of the research."""
        
        content_snippets = "\n\n".join([
            f"{c.get('title', 'Unknown')}: {c.get('snippet', c.get('content', ''))[:300]}"
            for c in all_content[:5]
        ])
        
        prompt = f"""Write a concise executive summary (150-200 words) for a research report on: {topic}

Key Information:
{content_snippets}

The summary should:
1. Clearly state what the topic is about
2. Highlight the most important findings
3. Be accessible to a general audience
4. Be compelling and informative

Write ONLY the executive summary text."""
        
        try:
            response = self.llm_manager.invoke_with_fallback([HumanMessage(content=prompt)])
            return response.content.strip()
        except Exception as e:
            print(f"Error generating summary: {e}")
            return f"This report provides a comprehensive analysis of {topic}."
    
    def format_citations(self, sources: List[Dict]) -> str:
        """Format citations in a standardized way."""
        citations = []
        for i, source in enumerate(sources, 1):
            title = source.get('title', 'Unknown Title')
            url = source.get('url', '')
            accessed = datetime.now().strftime("%B %d, %Y")
            
            citation = f"[{i}] {title}. Retrieved {accessed}. {url}"
            citations.append(citation)
        
        return "\n".join(citations)
    
    def compile_report(self, topic: str, summary: str, sections: List[str], 
                      section_titles: List[str], citations: str) -> str:
        """Compile all parts into a final markdown report."""
        
        report_parts = [
            f"# Research Report: {topic}",
            f"\n*Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}*\n",
            "---\n",
            "## Executive Summary\n",
            summary,
            "\n---\n"
        ]
        
        # Add sections
        for i, (title, content) in enumerate(zip(section_titles, sections), 1):
            report_parts.append(f"\n## {i}. {title}\n")
            report_parts.append(content)
            report_parts.append("\n")
        
        # Add citations
        report_parts.append("\n---\n")
        report_parts.append("## References\n")
        report_parts.append(citations)
        
        return "\n".join(report_parts)
    
    def run(self, state: Dict) -> Dict:
        """Main execution method for report writing."""
        print(f"\n📝 Report Writer Agent: Creating comprehensive report")
        
        topic = state.get('topic', 'Unknown Topic')
        raw_content = state.get('raw_content', [])
        verified_facts = state.get('verified_facts', [])
        search_results = state.get('search_results', [])
        
        if not raw_content:
            print("⚠️  No content available for report")
            state['final_report'] = f"# Research Report: {topic}\n\nInsufficient data to generate report."
            state['status'] = 'complete'
            return state
        
        # Generate executive summary
        print("  Creating executive summary...")
        summary = self.generate_executive_summary(topic, raw_content)
        
        # Create content summary for outline
        content_summary = "\n".join([
            f"- {c.get('title', 'Unknown')}" for c in raw_content[:10]
        ])
        
        # Generate outline
        print("  Generating report outline...")
        outline = self.generate_outline(topic, content_summary)
        
        # Write each section with rate limiting handled by LLMManager
        print(f"  Writing {len(outline)} sections...")
        section_contents = []
        section_titles = []
        
        for i, section in enumerate(outline):
            print(f"    Section {i+1}/{len(outline)}: {section.get('title', 'Unknown')}")
            content = self.write_section(section, raw_content, verified_facts, search_results)
            section_contents.append(content)
            section_titles.append(section.get('title', f'Section {i+1}'))
            # Note: Rate limiting delay is now handled by LLMManager
        
        # Format citations
        print("  Formatting citations...")
        citations = self.format_citations(raw_content)
        
        # Compile final report
        print("  Compiling final report...")
        final_report = self.compile_report(
            topic, summary, section_contents, section_titles, citations
        )
        
        # Update state
        state['summary'] = summary
        state['sections'] = [
            {'title': t, 'content': c} 
            for t, c in zip(section_titles, section_contents)
        ]
        state['citations'] = citations
        state['sources'] = [c.get('url', '') for c in raw_content]
        state['final_report'] = final_report
        state['status'] = 'complete'
        
        print(f"✅ Report complete! ({len(final_report)} characters)")
        
        return state

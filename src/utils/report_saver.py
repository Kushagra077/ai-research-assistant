"""Utilities for saving research reports in various formats."""
import os
from datetime import datetime
from typing import Dict
from pathlib import Path


class ReportSaver:
    """Handles saving reports in different formats."""
    
    def __init__(self, output_dir: str = "./outputs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_filename(self, topic: str, extension: str) -> str:
        """Generate a filename based on topic and timestamp."""
        # Clean topic for filename
        clean_topic = "".join(c if c.isalnum() or c in (' ', '-', '_') else '' for c in topic)
        clean_topic = clean_topic.replace(' ', '_')[:50]
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{clean_topic}_{timestamp}.{extension}"
    
    def save_markdown(self, report: str, topic: str) -> str:
        """Save report as markdown file.
        
        Args:
            report: The markdown report content
            topic: The research topic
            
        Returns:
            Path to the saved file
        """
        filename = self.generate_filename(topic, "md")
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return str(filepath)
    
    def save_json(self, state: Dict, topic: str) -> str:
        """Save complete state as JSON for further processing.
        
        Args:
            state: The complete workflow state
            topic: The research topic
            
        Returns:
            Path to the saved file
        """
        import json
        
        filename = self.generate_filename(topic, "json")
        filepath = self.output_dir / filename
        
        # Create a serializable copy of state
        serializable_state = {
            'topic': state.get('topic', ''),
            'research_depth': state.get('research_depth', ''),
            'search_queries': state.get('search_queries', []),
            'sources': state.get('sources', []),
            'summary': state.get('summary', ''),
            'sections': state.get('sections', []),
            'verified_facts': state.get('verified_facts', []),
            'final_report': state.get('final_report', ''),
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'num_sources': len(state.get('sources', [])),
                'num_facts': len(state.get('verified_facts', []))
            }
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(serializable_state, f, indent=2, ensure_ascii=False)
        
        return str(filepath)
    
    def save_report(self, state: Dict, format: str = "markdown") -> Dict[str, str]:
        """Save report in specified format(s).
        
        Args:
            state: The workflow state containing the report
            format: "markdown", "json", or "both"
            
        Returns:
            Dictionary with paths to saved files
        """
        topic = state.get('topic', 'research')
        report = state.get('final_report', '')
        saved_files = {}
        
        if format in ["markdown", "both"]:
            md_path = self.save_markdown(report, topic)
            saved_files['markdown'] = md_path
            print(f"📄 Markdown report saved: {md_path}")
        
        if format in ["json", "both"]:
            json_path = self.save_json(state, topic)
            saved_files['json'] = json_path
            print(f"📊 JSON data saved: {json_path}")
        
        return saved_files

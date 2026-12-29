"""LangGraph workflow for orchestrating the research agents."""
from langgraph.graph import StateGraph, END
from typing import Dict
from src.utils.state import ResearchState
from src.agents.research_agent import ResearchAgent
from src.agents.fact_checker_agent import FactCheckerAgent
from src.agents.report_writer_agent import ReportWriterAgent


class ResearchWorkflow:
    """Orchestrates the multi-agent research workflow using LangGraph."""
    
    def __init__(self):
        self.research_agent = ResearchAgent()
        vector_store = self.research_agent.vector_store
        self.fact_checker_agent = FactCheckerAgent(vector_store)
        self.report_writer_agent = ReportWriterAgent(vector_store)
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        
        # Create the graph
        workflow = StateGraph(dict)
        
        # Add nodes for each agent
        workflow.add_node("research", self._research_node)
        workflow.add_node("fact_check", self._fact_check_node)
        workflow.add_node("write_report", self._write_report_node)
        
        # Define the edges (workflow flow)
        workflow.set_entry_point("research")
        workflow.add_edge("research", "fact_check")
        workflow.add_edge("fact_check", "write_report")
        workflow.add_edge("write_report", END)
        
        return workflow.compile()
    
    def _research_node(self, state: Dict) -> Dict:
        """Node for the research agent."""
        return self.research_agent.run(state)
    
    def _fact_check_node(self, state: Dict) -> Dict:
        """Node for the fact checker agent."""
        return self.fact_checker_agent.run(state)
    
    def _write_report_node(self, state: Dict) -> Dict:
        """Node for the report writer agent."""
        return self.report_writer_agent.run(state)
    
    def run(self, topic: str, research_depth: str = "detailed") -> Dict:
        """Execute the research workflow.
        
        Args:
            topic: The research topic
            research_depth: "basic", "detailed", or "comprehensive"
            
        Returns:
            Final state with the generated report
        """
        # Initialize state
        initial_state = {
            "topic": topic,
            "research_depth": research_depth,
            "search_queries": [],
            "search_results": [],
            "raw_content": [],
            "extracted_facts": [],
            "fact_check_results": [],
            "verified_facts": [],
            "citations": [],
            "sources": [],
            "summary": "",
            "sections": [],
            "final_report": "",
            "iteration": 0,
            "messages": [],
            "errors": [],
            "status": "searching"
        }
        
        separator = "=" * 60
        print(f"\n{separator}")
        print(f"🚀 Starting Research Workflow")
        print(f"Topic: {topic}")
        print(f"Depth: {research_depth}")
        print(f"{separator}")
        
        # Execute the workflow
        final_state = self.graph.invoke(initial_state)
        
        print(f"\n{separator}")
        print(f"✅ Research Workflow Complete!")
        print(f"Status: {final_state.get('status', 'unknown')}")
        print(f"{separator}\n")
        
        return final_state


def create_workflow() -> ResearchWorkflow:
    """Factory function to create a workflow instance."""
    return ResearchWorkflow()

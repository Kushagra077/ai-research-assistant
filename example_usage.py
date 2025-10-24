"""Example usage of the AI Research Assistant programmatically."""
from dotenv import load_dotenv
from src.graph.workflow import create_workflow
from src.utils.report_saver import ReportSaver
from src.config import settings

# Load environment variables
load_dotenv()


def run_research_example():
    """Example: Run research programmatically."""
    
    # Define your research topic
    topic = "Impact of AI agents on software development"
    depth = "detailed"  # Options: "basic", "detailed", "comprehensive"
    
    print(f"Starting research on: {topic}")
    print(f"Research depth: {depth}\n")
    
    # Create and run the workflow
    workflow = create_workflow()
    final_state = workflow.run(topic, depth)
    
    # Save the report
    saver = ReportSaver(settings.output_directory)
    saved_files = saver.save_report(final_state, format="both")
    
    print("\nResearch complete!")
    print(f"Markdown report: {saved_files.get('markdown')}")
    print(f"JSON data: {saved_files.get('json')}")
    
    # Access results programmatically
    print(f"\nSummary:")
    print(final_state.get('summary', '')[:200] + "...")
    print(f"\nNumber of sources: {len(final_state.get('sources', []))}")
    print(f"Number of verified facts: {len(final_state.get('verified_facts', []))}")


def custom_configuration_example():
    """Example: Using custom configuration."""
    
    # You can override settings before running
    settings.max_sources_per_query = 3
    settings.enable_fact_checking = False
    
    topic = "Quick research topic"
    workflow = create_workflow()
    final_state = workflow.run(topic, "basic")
    
    print(f"Quick research complete: {len(final_state.get('final_report', ''))} characters")


if __name__ == "__main__":
    # Run the example
    run_research_example()
    
    # Uncomment to try custom configuration
    # custom_configuration_example()

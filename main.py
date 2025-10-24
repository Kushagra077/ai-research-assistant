"""Main entry point for the AI Research Assistant."""
import sys
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from src.config import settings
from src.graph.workflow import create_workflow
from src.utils.report_saver import ReportSaver

# Load environment variables
load_dotenv()

console = Console()


def print_banner():
    """Print application banner."""
    banner = """
    ╔═══════════════════════════════════════════════════╗
    ║                                                   ║
    ║      🤖 AI Research Assistant                    ║
    ║      Multi-Agent Research & Report Generator     ║
    ║                                                   ║
    ╚═══════════════════════════════════════════════════╝
    """
    console.print(banner, style="bold cyan")


def validate_configuration():
    """Validate that the application is properly configured."""
    is_valid, errors = settings.validate_setup()
    
    if not is_valid:
        console.print("\n[bold red]❌ Configuration Error[/bold red]")
        for error in errors:
            console.print(f"  • {error}", style="red")
        console.print("\n[yellow]Please set up your .env file with the required API keys.[/yellow]")
        console.print("[yellow]Copy .env.example to .env and add your API keys.[/yellow]\n")
        return False
    
    return True


def get_user_input():
    """Get research topic and parameters from user."""
    console.print("\n[bold]Let's start your research![/bold]\n")
    
    # Get topic
    topic = Prompt.ask(
        "[cyan]What topic would you like to research?[/cyan]",
        default="Latest developments in AI agents"
    )
    
    # Get research depth
    depth_choices = {
        "1": "basic",
        "2": "detailed",
        "3": "comprehensive"
    }
    
    console.print("\n[cyan]Research depth:[/cyan]")
    console.print("  1. Basic (2 queries, faster)")
    console.print("  2. Detailed (4 queries, balanced) [default]")
    console.print("  3. Comprehensive (6 queries, thorough)")
    
    depth_choice = Prompt.ask(
        "\nSelect depth",
        choices=["1", "2", "3"],
        default="2"
    )
    
    depth = depth_choices[depth_choice]
    
    return topic, depth


def display_summary(state: dict):
    """Display a summary of the research results."""
    console.print("\n[bold green]Research Complete![/bold green]\n")
    
    stats = [
        f"📚 Sources analyzed: {len(state.get('raw_content', []))}",
        f"✅ Facts verified: {len(state.get('verified_facts', []))}",
        f"📝 Report sections: {len(state.get('sections', []))}",
        f"📊 Total word count: ~{len(state.get('final_report', '').split())}"
    ]
    
    console.print(Panel(
        "\n".join(stats),
        title="Research Statistics",
        border_style="green"
    ))


def main():
    """Main application function."""
    print_banner()
    
    # Validate configuration
    if not validate_configuration():
        sys.exit(1)
    
    # Display configuration
    console.print(f"\n[dim]Using LLM: {settings.primary_llm_provider} ({settings.primary_model})[/dim]")
    console.print(f"[dim]Output directory: {settings.output_directory}[/dim]\n")
    
    # Get user input
    topic, depth = get_user_input()
    
    # Confirm before starting
    console.print(f"\n[yellow]Topic:[/yellow] {topic}")
    console.print(f"[yellow]Depth:[/yellow] {depth}")
    
    if not Confirm.ask("\n[cyan]Start research?[/cyan]", default=True):
        console.print("\n[yellow]Research cancelled.[/yellow]")
        sys.exit(0)
    
    try:
        # Create workflow
        workflow = create_workflow()
        
        # Run research
        console.print("\n[bold]Starting research workflow...[/bold]\n")
        final_state = workflow.run(topic, depth)
        
        # Display summary
        display_summary(final_state)
        
        # Save report
        saver = ReportSaver(settings.output_directory)
        saved_files = saver.save_report(final_state, format="both")
        
        console.print("\n[bold green]✨ All done![/bold green]")
        console.print("\nYour research report has been generated and saved.")
        console.print(f"\n[cyan]📄 Markdown:[/cyan] {saved_files.get('markdown', 'N/A')}")
        console.print(f"[cyan]📊 JSON:[/cyan] {saved_files.get('json', 'N/A')}\n")
        
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Research interrupted by user.[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[bold red]❌ Error:[/bold red] {str(e)}")
        console.print("\n[dim]Check your configuration and try again.[/dim]\n")
        sys.exit(1)


if __name__ == "__main__":
    main()

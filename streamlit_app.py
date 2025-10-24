"""Streamlit Web UI for AI Research Assistant."""
import streamlit as st
from dotenv import load_dotenv
import sys
import os
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.config import settings
from src.graph.workflow import create_workflow
from src.utils.report_saver import ReportSaver
from src.utils.llm_manager import LLMManager

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .stProgress > div > div > div > div {
        background-color: #667eea;
    }
    .stat-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)


def validate_config():
    """Validate configuration and show errors if needed."""
    is_valid, errors = settings.validate_setup()
    if not is_valid:
        st.error("⚠️ Configuration Error")
        for error in errors:
            st.warning(f"• {error}")
        st.info("💡 Please set up your .env file with the required API keys. See Setup Instructions in the sidebar.")
        return False
    return True


def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🤖 AI Research Assistant</h1>
        <p>Multi-Agent Research & Report Generator</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Model Selection
        st.subheader("🤖 Model Selection")
        
        available_models = LLMManager.get_available_models()
        
        # Provider selection
        provider = st.selectbox(
            "LLM Provider",
            options=["gemini", "mistral", "groq"],
            index=["gemini", "mistral", "groq"].index(settings.primary_llm_provider),
            help="Choose your LLM provider"
        )
        
        # Model selection based on provider
        model = st.selectbox(
            "Model",
            options=available_models.get(provider, []),
            help="Select specific model"
        )
        
        # Fallback options
        enable_fallback = st.checkbox(
            "Enable Model Fallback",
            value=settings.enable_fallback,
            help="Automatically switch models on rate limits"
        )
        
        if enable_fallback:
            st.caption("✅ Will automatically fallback to other models if rate limited")
        
        st.markdown("---")
        
        # Settings
        st.subheader("⚙️ Research Settings")
        
        depth = st.selectbox(
            "Research Depth",
            options=["basic", "detailed", "comprehensive"],
            index=1,
            help="Basic: 2 queries, Detailed: 4 queries, Comprehensive: 6 queries"
        )
        
        enable_fact_check = st.checkbox(
            "Enable Fact Checking",
            value=settings.enable_fact_checking,
            help="Verify claims across multiple sources"
        )
        
        max_sources = st.slider(
            "Max Sources per Query",
            min_value=3,
            max_value=10,
            value=settings.max_sources_per_query,
            help="Number of sources to analyze per search query"
        )
        
        # About
        st.markdown("---")
        st.subheader("📚 About")
        st.markdown("""
        This AI Research Assistant uses:
        - **LangGraph** for agent orchestration
        - **ChromaDB** for RAG
        - **DuckDuckGo** for web search
        - Multiple LLM providers
        
        [GitHub](https://github.com/yourusername/ai-research-assistant) | [Docs](./README.md)
        """)
        
        # Setup instructions
        with st.expander("🔧 Setup Instructions"):
            st.markdown("""
            ### Getting Started
            
            1. **Copy `.env.example` to `.env`**
            2. **Add your API keys:**
               - `GOOGLE_API_KEY` (Gemini)
               - `MISTRAL_API_KEY` (Mistral)
               - `GROQ_API_KEY` (Groq)
            3. **Optional:** Add `TAVILY_API_KEY` for better search
            4. **Run:** `streamlit run streamlit_app.py`
            
            Need help? Check `SETUP_GUIDE.md`
            """)
    
    # Main content
    if not validate_config():
        st.stop()
    
    # Input section
    st.subheader("🔍 Start Your Research")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        topic = st.text_input(
            "Research Topic",
            placeholder="e.g., Latest developments in AI agents, Quantum computing 2024, etc.",
            help="Enter any topic you want to research"
        )
    
    with col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        start_button = st.button("🚀 Generate Report", type="primary", use_container_width=True)
    
    # Example topics
    st.caption("💡 **Example topics:** Latest AI developments, Multi-agent systems, RAG architecture, LangChain updates")
    
    # Research execution
    if start_button and topic:
        # Update settings
        settings.primary_llm_provider = provider
        settings.primary_model = model
        settings.enable_fallback = enable_fallback
        settings.enable_fact_checking = enable_fact_check
        settings.max_sources_per_query = max_sources
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Create workflow
            status_text.text("🔄 Initializing research workflow...")
            progress_bar.progress(10)
            
            workflow = create_workflow()
            
            # Research phase
            status_text.text("🔍 Research Agent: Searching and gathering information...")
            progress_bar.progress(30)
            
            # Create container for live updates
            with st.expander("📊 Research Progress", expanded=True):
                progress_container = st.container()
            
            # Run workflow
            with progress_container:
                st.write("**Executing multi-agent workflow...**")
                
                # Research
                st.write("- 🔍 Generating search queries...")
                progress_bar.progress(40)
                
                st.write("- 🌐 Searching the web...")
                progress_bar.progress(50)
                
                st.write("- 📄 Extracting content from sources...")
                progress_bar.progress(60)
                
            # Execute workflow
            final_state = workflow.run(topic, depth)
            
            # Fact checking phase
            if enable_fact_check:
                status_text.text("✅ Fact Checker: Verifying information...")
                progress_bar.progress(70)
            
            # Writing phase
            status_text.text("📝 Report Writer: Generating comprehensive report...")
            progress_bar.progress(85)
            
            # Complete
            progress_bar.progress(100)
            status_text.text("✅ Research complete!")
            
            # Display results
            st.success("🎉 Report Generated Successfully!")
            
            # Statistics
            st.subheader("📊 Research Statistics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="stat-card">
                    <h3>📚 {len(final_state.get('raw_content', []))}</h3>
                    <p>Sources Analyzed</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="stat-card">
                    <h3>✅ {len(final_state.get('verified_facts', []))}</h3>
                    <p>Facts Verified</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="stat-card">
                    <h3>📝 {len(final_state.get('sections', []))}</h3>
                    <p>Report Sections</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                word_count = len(final_state.get('final_report', '').split())
                st.markdown(f"""
                <div class="stat-card">
                    <h3>📊 {word_count:,}</h3>
                    <p>Words Generated</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Report display
            st.markdown("---")
            st.subheader("📄 Generated Report")
            
            # Tabs for different views
            tab1, tab2, tab3, tab4 = st.tabs(["📝 Full Report", "📋 Summary", "🔗 Sources", "💾 Download"])
            
            with tab1:
                st.markdown(final_state.get('final_report', 'No report generated'))
            
            with tab2:
                st.markdown("### Executive Summary")
                st.write(final_state.get('summary', 'No summary available'))
                
                if final_state.get('verified_facts'):
                    st.markdown("### Key Verified Facts")
                    for i, fact in enumerate(final_state.get('verified_facts', [])[:5], 1):
                        st.write(f"{i}. {fact.get('claim', 'N/A')}")
                        st.caption(f"   Confidence: {fact.get('confidence', 0):.0%}")
            
            with tab3:
                st.markdown("### Sources Used")
                sources = final_state.get('raw_content', [])
                for i, source in enumerate(sources, 1):
                    with st.expander(f"Source {i}: {source.get('title', 'Unknown')}"):
                        st.write(f"**URL:** {source.get('url', 'N/A')}")
                        st.write(f"**Word Count:** {source.get('word_count', 0)}")
                        st.write(f"**Snippet:** {source.get('snippet', 'N/A')[:200]}...")
            
            with tab4:
                # Save report
                saver = ReportSaver(settings.output_directory)
                saved_files = saver.save_report(final_state, format="both")
                
                st.success("✅ Report saved to outputs folder!")
                
                # Download buttons
                st.download_button(
                    label="📥 Download Markdown Report",
                    data=final_state.get('final_report', ''),
                    file_name=f"{topic.replace(' ', '_')[:30]}_{datetime.now().strftime('%Y%m%d')}.md",
                    mime="text/markdown"
                )
                
                import json
                json_data = json.dumps({
                    'topic': final_state.get('topic'),
                    'summary': final_state.get('summary'),
                    'sources': [s.get('url') for s in final_state.get('raw_content', [])],
                    'verified_facts': final_state.get('verified_facts', [])
                }, indent=2)
                
                st.download_button(
                    label="📥 Download JSON Data",
                    data=json_data,
                    file_name=f"{topic.replace(' ', '_')[:30]}_{datetime.now().strftime('%Y%m%d')}.json",
                    mime="application/json"
                )
                
                st.info(f"📁 Files also saved to: `{settings.output_directory}/`")
        
        except Exception as e:
            st.error(f"❌ Error during research: {str(e)}")
            st.exception(e)
            st.info("💡 **Troubleshooting:**\n- Check your API keys in .env\n- Ensure internet connection\n- Try a different topic\n- Check logs for details")
    
    elif start_button and not topic:
        st.warning("⚠️ Please enter a research topic")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <p>Built with ❤️ using LangChain, LangGraph, and Streamlit</p>
        <p>Multi-Agent AI Research Assistant | Portfolio Project</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

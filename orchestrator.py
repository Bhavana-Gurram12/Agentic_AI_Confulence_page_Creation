# ============================================================================
# AGENTIC ORCHESTRATOR - MULTI-AGENT COORDINATION SYSTEM
# ============================================================================
# This is the main orchestrator that coordinates multiple AI agents to create
# a complete document processing and publishing pipeline. It demonstrates
# agentic AI principles by managing autonomous agents that work together
# toward a common goal.
#
# Agent Coordination:
# - Agent 1: Document Processor (PDF enhancement with AI)
# - Agent 2: Document Comparator (Quality assurance and validation)
# - Agent 3: Confluence Creator (Cloud publishing and collaboration)
#
# Key Features:
# - Interactive user interface for space and page selection
# - Automated workflow orchestration
# - Error handling and progress reporting
# - Integration with Atlassian Confluence
# ============================================================================

# Import required libraries for system operations and web requests
import os                           # File system operations
import requests                     # HTTP requests for Confluence API
from datetime import datetime       # Timestamp generation
from requests.auth import HTTPBasicAuth  # API authentication

# Import the three specialized agents
from agent_document_processor import DocumentProcessorAgent
from agent_document_comparator import DocumentComparatorAgent
from agent_confluence_creator import ConfluenceCreatorAgent

# ============================================================================
# CONFLUENCE CONFIGURATION
# ============================================================================
# Atlassian Confluence connection settings
# IMPORTANT: Store credentials in environment variables for security
CONFLUENCE_BASE_URL = os.getenv("CONFLUENCE_BASE_URL", "https://your-domain.atlassian.net")
CONFLUENCE_EMAIL = os.getenv("CONFLUENCE_EMAIL", "your-email@example.com")
CONFLUENCE_API_TOKEN = os.getenv("CONFLUENCE_API_TOKEN", "your-api-token-here")

class AgenticOrchestrator:
    """
    Multi-Agent Orchestration System
    
    This class implements the core agentic AI orchestrator that coordinates
    multiple specialized agents to achieve complex document processing goals.
    
    Agentic AI Principles Demonstrated:
    1. Goal-Oriented Behavior: Transform PDFs into enhanced Confluence pages
    2. Autonomous Decision Making: Each agent operates independently
    3. Multi-Agent Coordination: Orchestrator manages agent interactions
    4. Adaptive Workflow: Handles errors and adjusts processing as needed
    5. User Interaction: Provides intelligent interface for user preferences
    
    The orchestrator acts as a "manager agent" that delegates specific tasks
    to specialized worker agents, each with their own expertise and capabilities.
    """
    
    def __init__(self):
        """
        Initialize the Agentic Orchestrator
        
        Sets up connections to Confluence and initializes all three
        specialized agents for the document processing pipeline.
        """
        # Store Confluence connection details
        self.base_url = CONFLUENCE_BASE_URL
        self.auth = HTTPBasicAuth(CONFLUENCE_EMAIL, CONFLUENCE_API_TOKEN)
        
        # ====================================================================
        # AGENT INITIALIZATION
        # ====================================================================
        # Initialize the three specialized agents
        print("🤖 Initializing AI Agents...")
        
        # Agent 1: Document Processing and AI Enhancement
        self.agent1 = DocumentProcessorAgent()
        print("   ✅ Agent 1: Document Processor - Ready")
        
        # Agent 2: Quality Assurance and Validation
        self.agent2 = DocumentComparatorAgent()
        print("   ✅ Agent 2: Document Comparator - Ready")
        
        # Agent 3: Cloud Publishing and Collaboration
        self.agent3 = ConfluenceCreatorAgent(CONFLUENCE_BASE_URL, CONFLUENCE_EMAIL, CONFLUENCE_API_TOKEN)
        print("   ✅ Agent 3: Confluence Creator - Ready")
        
        print("🔗 Confluence connection established")
    
    def list_spaces(self):
        """
        Retrieve Available Confluence Spaces
        
        Queries the Confluence API to get a list of all available spaces
        that the user has access to, for interactive space selection.
        
        Returns:
            list: List of tuples (space_key, space_name) for user selection
        """
        print("    📁 Fetching available Confluence spaces...")
        
        try:
            # Query Confluence REST API for spaces
            url = f"{self.base_url}/wiki/rest/api/space"
            response = requests.get(url, auth=self.auth)
            
            if response.status_code == 200:
                spaces_data = response.json()
                spaces = [(s['key'], s['name']) for s in spaces_data['results']]
                print(f"       ✅ Found {len(spaces)} accessible spaces")
                return spaces
            else:
                print(f"       ❌ Failed to fetch spaces: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"       ❌ Exception fetching spaces: {str(e)}")
            return []
    
    def auto_select_space_and_parent(self):
        """
        Autonomous Space and Parent Selection
        
        Uses intelligent decision-making to automatically select:
        1. The most appropriate Confluence space
        2. A suitable parent page (if any)
        
        Decision Logic:
        - Prefers spaces with 'DOC', 'TEAM', or 'PROJECT' in the name
        - Falls back to the first available space
        - Selects recent pages as potential parents
        
        Returns:
            tuple: (space_key, parent_id) or (None, None) if failed
        """
        print("🤖 Agent Decision: Autonomous space selection...")
        
        # Get available spaces
        spaces = self.list_spaces()
        if not spaces:
            print("    ❌ No accessible spaces found")
            return None, None
        
        # Intelligent space selection
        preferred_keywords = ['DOC', 'TEAM', 'PROJECT', 'AI', 'DOCUMENT']
        selected_space = None
        
        # First, try to find a space with preferred keywords
        for space_key, space_name in spaces:
            for keyword in preferred_keywords:
                if keyword.lower() in space_name.lower() or keyword.lower() in space_key.lower():
                    selected_space = (space_key, space_name)
                    print(f"    🎯 Selected space: {space_name} ({space_key}) - matches '{keyword}'")
                    break
            if selected_space:
                break
        
        # Fallback to first available space
        if not selected_space:
            selected_space = spaces[0]
            print(f"    📁 Using first available space: {selected_space[1]} ({selected_space[0]})")
        
        space_key = selected_space[0]
        
        # Get pages in selected space for parent selection
        pages = self.list_pages(space_key)
        parent_id = None
        
        if pages:
            # Select first page as parent (most recent or main page)
            parent_id = pages[0][0]
            print(f"    📄 Selected parent page: {pages[0][1]} (ID: {parent_id})")
        
        return space_key, parent_id
        
    def list_pages(self, space_key):
        """
        Retrieve Pages in Specified Confluence Space
        
        Args:
            space_key (str): The key of the Confluence space to query
            
        Returns:
            list: List of tuples (page_id, page_title) for user selection
        """
        print(f"    📄 Fetching pages in space '{space_key}'...")
        
        try:
            url = f"{self.base_url}/wiki/rest/api/space/{space_key}/content/page"
            response = requests.get(url, auth=self.auth)
            
            if response.status_code == 200:
                pages_data = response.json()
                pages = [(p['id'], p['title']) for p in pages_data['results']]
                print(f"       ✅ Found {len(pages)} pages in space")
                return pages
            else:
                print(f"       ❌ Failed to fetch pages: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"       ❌ Exception fetching pages: {str(e)}")
            return []
    
    def upload_to_confluence(self, pdf_path, space_key, title, parent_id=None):
        """
        Alternative: Upload PDF as Attachment (Simple Method)
        
        This method provides an alternative approach by uploading the PDF
        as a file attachment rather than converting content to HTML.
        Useful as a fallback option if content conversion fails.
        
        Args:
            pdf_path (str): Path to the PDF file to upload
            space_key (str): Target Confluence space
            title (str): Page title
            parent_id (str, optional): Parent page ID
            
        Returns:
            str: URL of created page with PDF attachment, or None if failed
        """
        print(f"    📎 Alternative upload: PDF as attachment...")
        
        try:
            # ================================================================
            # CREATE PLACEHOLDER PAGE
            # ================================================================
            url = f"{self.base_url}/wiki/rest/api/content"
            
            # Create basic page payload
            payload = {
                "type": "page",
                "title": title,
                "space": {"key": space_key},
                "body": {
                    "storage": {
                        "value": "<p>AI Enhanced Document - See attachment below</p>", 
                        "representation": "storage"
                    }
                }
            }
            
            # Add parent relationship if specified
            if parent_id:
                payload["ancestors"] = [{"id": parent_id}]
            
            # Create the page
            response = requests.post(
                url, 
                auth=self.auth,
                headers={"Content-Type": "application/json"}, 
                json=payload
            )
            
            if response.status_code == 200:
                page_id = response.json()['id']
                print(f"       ✅ Placeholder page created: {page_id}")
                
                # ============================================================
                # ATTACH PDF FILE
                # ============================================================
                attachment_url = f"{self.base_url}/wiki/rest/api/content/{page_id}/child/attachment"
                
                with open(pdf_path, 'rb') as pdf_file:
                    files = {'file': (os.path.basename(pdf_path), pdf_file, 'application/pdf')}
                    
                    attach_response = requests.post(
                        attachment_url,
                        auth=self.auth,
                        headers={"X-Atlassian-Token": "nocheck"},
                        files=files
                    )
                    
                    if attach_response.status_code == 200:
                        page_url = f"{self.base_url}/wiki/spaces/{space_key}/pages/{page_id}"
                        print(f"       ✅ PDF attached successfully")
                        return page_url
                    else:
                        print(f"       ❌ PDF attachment failed: {attach_response.status_code}")
                        return None
            else:
                print(f"       ❌ Page creation failed: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"       ❌ Exception during upload: {str(e)}")
            return None
    
    def autonomous_process(self, pdf_path):
        """
        Fully Autonomous Document Processing Pipeline
        
        This method embodies true agentic AI principles by:
        1. Making intelligent decisions without human intervention
        2. Automatically selecting optimal Confluence space and parent
        3. Orchestrating all three agents autonomously
        4. Handling errors and adapting workflow as needed
        5. Providing comprehensive progress reporting
        
        Args:
            pdf_path (str): Path to the PDF file to process
            
        Returns:
            str: URL of created Confluence page, or None if failed
        """
        print("🚀 AUTONOMOUS AGENTIC AI ORCHESTRATOR")
        print("="*60)
        print("🎯 Mission: Transform PDF to enhanced Confluence page")
        print(f"📄 Input Document: {os.path.basename(pdf_path)}")
        print("🤖 Mode: Fully Autonomous (No Human Intervention)")
        
        # ====================================================================
        # AUTONOMOUS DECISION PHASE
        # ====================================================================
        print("\n🧠 Phase 0: Autonomous Decision Making")
        print("-" * 40)
        
        # Auto-select space and parent page
        space_key, parent_id = self.auto_select_space_and_parent()
        if not space_key:
            print("❌ Autonomous space selection failed - aborting")
            return None
        
        # Generate intelligent page title
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        title = f"AI Enhanced: {base_name} ({timestamp})"
        print(f"    🏷️ Generated title: {title}")
        
        # ====================================================================
        # AGENT COORDINATION PHASE
        # ====================================================================
        print("\n🤖 Multi-Agent Coordination")
        print("-" * 30)
        
        try:
            # Agent 1: Document Processing
            enhanced_pdf, content, images = self.agent1.process(
                pdf_path, 
                f"enhanced_{os.path.basename(pdf_path)}"
            )
            
            # Agent 2: Quality Validation
            comparison_result = self.agent2.compare_structure(
                pdf_path, 
                enhanced_pdf
            )
            
            # Agent 3: Confluence Publishing
            confluence_url = self.agent3.create_confluence_page(
                content, 
                images, 
                space_key, 
                title, 
                parent_id
            )
            
            # ================================================================
            # MISSION COMPLETE
            # ================================================================
            if confluence_url:
                print("\n✅ AUTONOMOUS MISSION COMPLETE!")
                print("="*50)
                print(f"📄 Document processed: {os.path.basename(pdf_path)}")
                print(f"📁 Published to space: {space_key}")
                print(f"🔗 Confluence URL: {confluence_url}")
                print(f"📊 Quality score: {comparison_result.get('similarity_score', 'N/A')}%")
                return confluence_url
            else:
                print("\n❌ Confluence publishing failed")
                return None
                
        except Exception as e:
            print(f"\n❌ Autonomous processing failed: {str(e)}")
            # Fallback: Upload as PDF attachment
            print("🔄 Attempting fallback: PDF attachment upload...")
            return self.upload_to_confluence(pdf_path, space_key, title, parent_id)
    
    def run(self, pdf_path):
        """
        Main Agentic Orchestration Workflow
        
        Coordinates all three agents to process a PDF document through
        the complete enhancement and publishing pipeline:
        
        1. User Interaction: Collect preferences for space and hierarchy
        2. Agent 1: Process and enhance the document with AI
        3. Agent 2: Validate quality and structure preservation
        4. Agent 3: Publish to Confluence with proper formatting
        
        This method demonstrates agentic AI orchestration by managing
        autonomous agents that work together toward a common goal.
        
        Args:
            pdf_path (str): Path to the PDF file to process
        """
        # ====================================================================
        # ORCHESTRATOR INITIALIZATION
        # ====================================================================
        print("🚀 Agentic AI Document Orchestrator")
        print("="*60)
        print("🎯 Mission: Transform PDF into enhanced Confluence page")
        print(f"📄 Input Document: {os.path.basename(pdf_path)}")
        print(f"🕰️ Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # ====================================================================
        # PHASE 1: USER INTERACTION & PREFERENCES
        # ====================================================================
        print("\n📝 Phase 1: User Preferences Collection")
        print("-" * 45)
        
        # Get available Confluence spaces
        print("\n📁 Available Confluence Spaces:")
        spaces = self.list_spaces()
        
        if not spaces:
            print("❌ No accessible spaces found. Check your Confluence permissions.")
            return
        
        # Display spaces for user selection
        for i, (key, name) in enumerate(spaces):
            print(f"  {i+1}. {key} - {name}")
        
        # Get user's space selection
        while True:
            try:
                space_choice = input("\n🔢 Select space number: ").strip()
                space_index = int(space_choice) - 1
                if 0 <= space_index < len(spaces):
                    space_key = spaces[space_index][0]
                    space_name = spaces[space_index][1]
                    print(f"   ✅ Selected: {space_key} - {space_name}")
                    break
                else:
                    print("   ⚠️ Invalid selection. Please try again.")
            except (ValueError, IndexError):
                print("   ⚠️ Please enter a valid number.")
        
        # Get pages in selected space for parent selection
        print(f"\n📄 Pages in '{space_key}' (for parent page selection):")
        pages = self.list_pages(space_key)
        
        # Display parent page options
        print("  0. No parent (create at root level)")
        for i, (pid, title) in enumerate(pages[:10]):  # Show first 10 pages
            print(f"  {i+1}. {title}")
        
        if len(pages) > 10:
            print(f"  ... and {len(pages) - 10} more pages")
        
        # Get user's parent page selection
        while True:
            try:
                parent_choice = input("\n🔢 Select parent page (0 for root): ").strip()
                parent_index = int(parent_choice)
                
                if parent_index == 0:
                    parent_id = None
                    print("   ✅ Selected: Root level (no parent)")
                    break
                elif 1 <= parent_index <= len(pages):
                    parent_id = pages[parent_index - 1][0]
                    parent_title = pages[parent_index - 1][1]
                    print(f"   ✅ Selected parent: {parent_title}")
                    break
                else:
                    print("   ⚠️ Invalid selection. Please try again.")
            except (ValueError, IndexError):
                print("   ⚠️ Please enter a valid number.")
        
        # Get document title from user
        doc_title = input("\n📝 Enter document title: ").strip()
        if not doc_title:
            # Generate default title if none provided
            doc_title = f"Enhanced Document - {datetime.now().strftime('%Y%m%d_%H%M%S')}"
            print(f"   ℹ️ Using default title: {doc_title}")
        
        print(f"\n✅ User preferences collected successfully!")
        
        # ====================================================================
        # PHASE 2: AGENT 1 - DOCUMENT PROCESSING & AI ENHANCEMENT
        # ====================================================================
        print("\n" + "="*60)
        print("🤖 AGENT COORDINATION: Starting Multi-Agent Pipeline")
        print("="*60)
        
        # Generate output path for enhanced PDF
        output_path = f"enhanced_{os.path.basename(pdf_path)}"
        
        # Execute Agent 1: Document processing and AI enhancement
        try:
            enhanced_pdf, content, images = self.agent1.process(pdf_path, output_path)
            print(f"\n✅ Agent 1 completed successfully!")
        except Exception as e:
            print(f"\n❌ Agent 1 failed: {str(e)}")
            print("   Aborting pipeline due to processing failure.")
            return
        
        # ====================================================================
        # PHASE 3: AGENT 2 - QUALITY ASSURANCE & VALIDATION
        # ====================================================================
        # Execute Agent 2: Document comparison and validation
        try:
            comparison = self.agent2.compare_structure(pdf_path, enhanced_pdf)
            print(f"\n✅ Agent 2 completed successfully!")
            
            # Check if quality gates passed
            if not comparison.get('overall_match', False):
                print("\n⚠️ Quality gates failed - proceeding autonomously")
                print("   🤖 AI Decision: Continuing with Confluence upload despite quality concerns")
                    
        except Exception as e:
            print(f"\n❌ Agent 2 failed: {str(e)}")
            print("   Proceeding without validation (quality unknown)")
        
        # ====================================================================
        # PHASE 4: AGENT 3 - CONFLUENCE PUBLISHING
        # ====================================================================
        # Execute Agent 3: Confluence page creation and publishing
        try:
            confluence_url = self.agent3.create_confluence_page(
                content, images, space_key, doc_title, parent_id
            )
            
            if confluence_url:
                print(f"\n✅ Agent 3 completed successfully!")
            else:
                print(f"\n❌ Agent 3 failed to create Confluence page")
                confluence_url = None
                
        except Exception as e:
            print(f"\n❌ Agent 3 failed: {str(e)}")
            confluence_url = None
        
        # ====================================================================
        # MISSION COMPLETE: FINAL RESULTS
        # ====================================================================
        print("\n" + "="*60)
        print("🏆 AGENTIC ORCHESTRATION COMPLETE")
        print("="*60)
        
        if confluence_url:
            print(f"🎉 ✅ SUCCESS! Document processing pipeline completed")
            print(f"\n📊 Final Results:")
            print(f"   📄 Original PDF: {pdf_path}")
            print(f"   🤖 Enhanced PDF: {output_path}")
            print(f"   🔗 Confluence Page: {confluence_url}")
            print(f"   📁 Published to: {space_key} space")
            if parent_id:
                print(f"   📂 Under parent page: {parent_id}")
            
            # Display processing statistics
            if 'comparison' in locals():
                print(f"\n📊 Quality Metrics:")
                print(f"   • Text similarity: {comparison.get('similarity_percent', 0):.1f}%")
                print(f"   • Images preserved: {comparison.get('images_match', False)}")
                print(f"   • Tables preserved: {comparison.get('tables_match', False)}")
        else:
            print(f"⚠️ ❌ PARTIAL SUCCESS: Document enhanced but Confluence upload failed")
            print(f"\n📊 Partial Results:")
            print(f"   📄 Original PDF: {pdf_path}")
            print(f"   🤖 Enhanced PDF: {output_path} (saved locally)")
            print(f"   ❌ Confluence upload: Failed")
            print(f"\n🛠️ You can manually upload the enhanced PDF or retry the process")
        
        print(f"\n🕰️ Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("🚀 Agentic AI Orchestrator - Mission Complete!")

# ============================================================================
# MAIN EXECUTION - INTERACTIVE DOCUMENT PROCESSING
# ============================================================================
if __name__ == "__main__":
    """
    Interactive Document Processing Entry Point
    
    Provides a user-friendly interface for processing PDF documents
    through the complete agentic AI pipeline.
    """
    print("🚀 Welcome to the Agentic AI Document Orchestrator!")
    print("🎯 Transform your PDFs into enhanced Confluence pages")
    print("-" * 60)
    
    # Initialize the orchestrator
    try:
        orchestrator = AgenticOrchestrator()
        print("✅ Orchestrator initialized successfully!")
    except Exception as e:
        print(f"❌ Failed to initialize orchestrator: {str(e)}")
        print("   Please check your Confluence credentials and connection.")
        exit(1)
    
    # Get PDF file path from user
    while True:
        pdf_file = input("\n📄 Enter PDF file path (or 'quit' to exit): ").strip()
        
        if pdf_file.lower() == 'quit':
            print("👋 Goodbye! Thanks for using the Agentic AI Orchestrator.")
            break
        
        # Remove quotes if user wrapped path in quotes
        pdf_file = pdf_file.strip('"\'')
        
        # Check if file exists and is a PDF
        if os.path.exists(pdf_file):
            if pdf_file.lower().endswith('.pdf'):
                print(f"✅ PDF file found: {pdf_file}")
                
                # Start the agentic processing pipeline
                try:
                    orchestrator.run(pdf_file)
                except KeyboardInterrupt:
                    print("\n⚠️ Process interrupted by user")
                except Exception as e:
                    print(f"\n❌ Unexpected error: {str(e)}")
                    print("   Please check the logs and try again.")
                
                # Ask if user wants to process another file
                another = input("\n🔄 Process another file? (y/n): ").strip().lower()
                if another != 'y':
                    print("👋 Thanks for using the Agentic AI Orchestrator!")
                    break
            else:
                print("❌ File must be a PDF. Please select a .pdf file.")
        else:
            print("❌ File not found. Please check the path and try again.")
            print("   Tip: Use absolute paths or ensure the file is in the current directory.")

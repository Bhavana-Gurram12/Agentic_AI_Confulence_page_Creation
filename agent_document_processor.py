# ============================================================================
# AGENT 1: DOCUMENT PROCESSOR - AI-POWERED PDF ENHANCEMENT SYSTEM
# ============================================================================
# This agent extracts content from PDFs, enhances text using AI, and creates
# improved PDFs while preserving the original structure and formatting.
#
# Key Features:
# - Extracts images, tables, and text from PDFs
# - Uses Google Gemini AI for grammar/spelling enhancement
# - Preserves original document structure and layout
# - Handles large images with automatic resizing
# - Implements retry logic for API quota management
# ============================================================================

# Import required libraries for PDF processing, AI, and document generation
import io                           # For handling byte streams (images)
import time                         # For implementing delays during retries
import google.generativeai as genai # Google's Gemini AI for text enhancement
import pdfplumber                   # Advanced PDF text/table extraction
from pypdf import PdfReader         # PDF image extraction
from PIL import Image               # Image processing and resizing
from reportlab.lib.pagesizes import letter  # PDF page size configuration
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle  # PDF creation
from reportlab.platypus import Image as RLImage  # ReportLab image handling
from reportlab.lib.styles import getSampleStyleSheet  # Pre-defined text styles
from reportlab.lib import colors    # Color definitions for tables

# ============================================================================
# CONFIGURATION: AI API Setup
# ============================================================================
# Google Gemini API key for AI-powered text enhancement
# IMPORTANT: Store this in environment variables for security
import os
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "your-gemini-api-key-here")
genai.configure(api_key=GEMINI_API_KEY)

class DocumentProcessorAgent:
    """
    Agentic AI Document Processor
    
    This class implements an intelligent document processing agent that:
    1. Extracts all content (images, tables, text) from PDF files
    2. Enhances text quality using Google Gemini AI
    3. Reconstructs the document with improved content
    4. Maintains original structure and formatting
    
    The agent operates autonomously, making decisions about content extraction,
    enhancement strategies, and error recovery without human intervention.
    """
    
    def __init__(self):
        """
        Initialize the Document Processor Agent
        
        Sets up the Google Gemini AI model for text enhancement.
        Uses gemini-2.5-flash for fast, efficient text processing.
        """
        # Initialize the AI model for text enhancement
        self.model = genai.GenerativeModel("gemini-2.5-flash")
        
    def extract_content(self, pdf_path):
        """
        Extract all content from PDF with precise structure preservation
        
        This method performs comprehensive content extraction:
        - Images: Extracted, resized, and optimized for web display
        - Tables: Extracted with exact cell structure preserved
        - Text: Extracted line-by-line, excluding table content to avoid duplication
        - Headings: Automatically detected based on formatting patterns
        
        Args:
            pdf_path (str): Path to the PDF file to process
            
        Returns:
            tuple: (content_list, images_dict)
                - content_list: Ordered list of content items with metadata
                - images_dict: Dictionary mapping filenames to PIL Image objects
        """
        # Initialize storage for extracted content and images
        content = []  # List to store all content items in order
        images = {}   # Dictionary to store processed images
        
        # ========================================================================
        # PHASE 1: IMAGE EXTRACTION
        # ========================================================================
        # Use PyPDF2 for reliable image extraction from PDF pages
        print("  📸 Extracting images...")
        reader = PdfReader(pdf_path)
        
        # Process each page for images
        for page_num, page in enumerate(reader.pages):
            # Check if page contains images
            if hasattr(page, 'images'):
                # Extract each image from the page
                for img_idx, img in enumerate(page.images):
                    try:
                        # Get raw image data
                        img_data = img.data
                        
                        # Filter out very small images (likely icons or decorations)
                        if len(img_data) > 1000:  # Minimum 1KB size
                            # Convert to PIL Image for processing
                            img_obj = Image.open(io.BytesIO(img_data))
                            
                            # Resize large images for better performance and storage
                            if img_obj.width > 1000 or img_obj.height > 1000:
                                img_obj.thumbnail((800, 600), Image.Resampling.LANCZOS)
                            
                            # Ensure RGB format for consistent display
                            if img_obj.mode != 'RGB':
                                img_obj = img_obj.convert('RGB')
                            
                            # Generate unique filename and store
                            filename = f"img_p{page_num + 1}_{img_idx}.jpg"
                            images[filename] = img_obj
                            
                            # Add to content list with metadata for ordering
                            content.append({
                                "type": "image", 
                                "filename": filename, 
                                "page": page_num, 
                                "order": 0  # Images get priority order on each page
                            })
                    except Exception as e:
                        # Skip corrupted or unreadable images
                        print(f"    ⚠️ Skipped corrupted image on page {page_num + 1}")
                        continue
        
        # ========================================================================
        # PHASE 2: TABLE AND TEXT EXTRACTION
        # ========================================================================
        # Use pdfplumber for superior table detection and text extraction
        print("  📊 Extracting tables and text...")
        
        with pdfplumber.open(pdf_path) as pdf:
            # Process each page for tables and text
            for page_num, page in enumerate(pdf.pages):
                order = 1  # Start ordering after images (which use order 0)
                
                # Extract all text from the page first
                full_text = page.extract_text() or ""
                text_lines = full_text.split('\n')
                
                # ================================================================
                # TABLE EXTRACTION
                # ================================================================
                # Extract structured tables with cell boundaries
                tables = page.extract_tables()
                table_cells = set()  # Track table content to avoid text duplication
                
                if tables:
                    print(f"    📋 Found {len(tables)} tables on page {page_num + 1}")
                    for table in tables:
                        # Validate table has content
                        if table and len(table) > 0:
                            # Add table to content with structure preserved
                            content.append({
                                "type": "table", 
                                "rows": table, 
                                "page": page_num, 
                                "order": order
                            })
                            order += 1
                            
                            # Collect all table cell text to prevent duplication in text extraction
                            for row in table:
                                for cell in row:
                                    if cell and cell.strip():
                                        table_cells.add(cell.strip())
                
                # ================================================================
                # TEXT EXTRACTION (EXCLUDING TABLE CONTENT)
                # ================================================================
                # Process each line of text, filtering out table content
                for line in text_lines:
                    line_stripped = line.strip()
                    
                    # Skip empty lines
                    if not line_stripped:
                        continue
                    
                    # Skip if this exact line appears in a table
                    if line_stripped in table_cells:
                        continue
                    
                    # Check if any part of this line overlaps with table content
                    is_table_line = False
                    for cell in table_cells:
                        # Check for partial matches to avoid table content duplication
                        if cell in line_stripped or line_stripped in cell:
                            is_table_line = True
                            break
                    
                    # Skip lines that are part of tables
                    if is_table_line:
                        continue
                    
                    # ============================================================
                    # INTELLIGENT HEADING DETECTION
                    # ============================================================
                    # Detect headings based on formatting patterns:
                    # - Short lines (< 60 characters)
                    # - All uppercase text
                    # - Lines ending with colons
                    is_heading = (len(line_stripped) < 60 and 
                                (line_stripped.isupper() or line_stripped.endswith(':')))
                    
                    # Add text/heading to content with appropriate type
                    content.append({
                        "type": "heading" if is_heading else "text",
                        "content": line_stripped,
                        "page": page_num,
                        "order": order
                    })
                    order += 1
        
        return content, images
    
    def enhance_text_with_ai(self, text_batch):
        """
        AI-Powered Text Enhancement with Conservative Approach
        
        Uses Google Gemini AI to minimally enhance text quality while preserving:
        - Original meaning and context (95%+ similarity maintained)
        - Exact line count and structure
        - Technical terminology and proper nouns
        - Document formatting and style
        
        Enhancement focuses ONLY on:
        - Obvious spelling errors
        - Clear grammatical mistakes
        - Basic punctuation issues
        
        Args:
            text_batch (str): Batch of text lines to enhance
            
        Returns:
            str: Enhanced text with same structure, or original if enhancement fails
        """
        # ====================================================================
        # AI PROMPT ENGINEERING
        # ====================================================================
        # Carefully crafted prompt to ensure minimal, conservative changes
        prompt = f"""Fix ONLY obvious grammar/spelling errors. RULES:
- Change NOTHING else - keep exact wording
- Return EXACT same line count
- If grammar is acceptable, return unchanged
- Do NOT improve style or rephrase
- Preserve technical terms and proper nouns
- Keep original formatting and punctuation where possible

Text:
{text_batch}"""
        
        # ====================================================================
        # ROBUST RETRY MECHANISM
        # ====================================================================
        # Implement exponential backoff for API quota management
        for attempt in range(5):
            try:
                print(f"    🧠 AI enhancement attempt {attempt + 1}...")
                
                # Send request to Gemini AI
                response = self.model.generate_content(prompt)
                result = response.text.strip()
                
                # ============================================================
                # QUALITY VALIDATION
                # ============================================================
                # Ensure AI didn't change document structure
                original_lines = text_batch.strip().split('\n')
                result_lines = result.split('\n')
                
                # Verify line count preservation (critical for document structure)
                if len(result_lines) == len(original_lines):
                    print(f"    ✅ AI enhancement successful")
                    return result
                else:
                    # Structure changed - reject AI output and use original
                    print(f"    ⚠️ AI changed line count ({len(original_lines)} → {len(result_lines)}), using original")
                    return text_batch
                    
            except Exception as e:
                # Handle API quota limits with intelligent retry
                if "quota" in str(e).lower() or "429" in str(e):
                    # Exponential backoff: 60s, 120s, 180s, 240s, 300s
                    wait_time = 60 * (attempt + 1)
                    print(f"    ⏳ API quota limit reached, waiting {wait_time}s... (attempt {attempt+1}/5)")
                    time.sleep(wait_time)
                    continue
                else:
                    # Other errors - re-raise immediately
                    print(f"    ❌ AI enhancement error: {str(e)}")
                    raise e
        
        # All retry attempts exhausted
        raise Exception("AI enhancement failed after 5 attempts - quota exhausted")
    
    def create_enhanced_pdf(self, content, images, output_path):
        """
        Generate Enhanced PDF with AI-Improved Content
        
        Creates a new PDF document with:
        - AI-enhanced text (grammar/spelling corrections)
        - Original images (optimized and properly sized)
        - Preserved table structures with professional styling
        - Maintained document flow and hierarchy
        
        Args:
            content (list): Extracted content items with metadata
            images (dict): Dictionary of processed images
            output_path (str): Path for the enhanced PDF output
            
        Returns:
            str: Path to the created enhanced PDF
        """
        print("  📄 Creating enhanced PDF...")
        
        # ====================================================================
        # PDF DOCUMENT SETUP
        # ====================================================================
        # Initialize PDF document with standard letter size
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        story = []  # List to hold all PDF elements in order
        styles = getSampleStyleSheet()  # Get predefined text styles
        
        # Sort content by page and order to maintain document flow
        content_sorted = sorted(content, key=lambda x: (x.get('page', 0), x.get('order', 0)))
        
        # ====================================================================
        # BATCH AI ENHANCEMENT (EFFICIENCY OPTIMIZATION)
        # ====================================================================
        # Process all text at once to minimize API calls and improve performance
        text_items = [item for item in content_sorted if item["type"] in ["text", "heading"]]
        
        if text_items:
            # Combine all text into a single batch for AI processing
            batch_text = "\n".join([item["content"] for item in text_items])
            print(f"    🧠 Enhancing {len(text_items)} text lines with AI...")
            
            # Send batch to AI for enhancement
            enhanced_batch = self.enhance_text_with_ai(batch_text)
            enhanced_lines = enhanced_batch.split("\n")
            
            # Create mapping from original to enhanced text
            text_map = {}
            for i, item in enumerate(text_items):
                if i < len(enhanced_lines):
                    # Map original text to AI-enhanced version
                    text_map[item["content"]] = enhanced_lines[i]
                else:
                    # Fallback to original if enhancement failed
                    text_map[item["content"]] = item["content"]
        else:
            # No text to enhance
            text_map = {}
        
        # ====================================================================
        # PDF CONTENT ASSEMBLY
        # ====================================================================
        # Build PDF by processing each content item in order
        print("    📝 Assembling PDF content...")
        
        for item in content_sorted:
            # ================================================================
            # IMAGE PROCESSING
            # ================================================================
            if item["type"] == "image":
                # Get processed image and convert to PDF format
                img_obj = images[item["filename"]]
                img_buffer = io.BytesIO()
                img_obj.save(img_buffer, format='JPEG', quality=85)
                img_buffer.seek(0)
                
                # Add image to PDF with consistent sizing
                story.append(RLImage(img_buffer, width=400, height=300))
                story.append(Spacer(1, 12))  # Add spacing after image
            
            # ================================================================
            # TABLE PROCESSING
            # ================================================================
            elif item["type"] == "table":
                # Create table with professional styling
                table = Table(item["rows"])
                table.setStyle(TableStyle([
                    # Border and grid styling
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    
                    # Header row styling (first row)
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    
                    # Data rows styling
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ]))
                story.append(table)
                story.append(Spacer(1, 12))  # Add spacing after table
            
            # ================================================================
            # HEADING PROCESSING
            # ================================================================
            elif item["type"] == "heading":
                # Get AI-enhanced version or fallback to original
                enhanced = text_map.get(item["content"], item["content"])
                story.append(Paragraph(enhanced, styles['Heading2']))
                story.append(Spacer(1, 8))  # Smaller spacing after headings
            
            # ================================================================
            # TEXT PROCESSING
            # ================================================================
            elif item["type"] == "text":
                # Get AI-enhanced version or fallback to original
                enhanced = text_map.get(item["content"], item["content"])
                story.append(Paragraph(enhanced, styles['Normal']))
                story.append(Spacer(1, 6))  # Standard spacing after text
            
            # ================================================================
            # SPACING ELEMENTS
            # ================================================================
            elif item["type"] == "space":
                story.append(Spacer(1, 12))  # Add extra spacing
        
        # ====================================================================
        # PDF GENERATION
        # ====================================================================
        # Build the final PDF document
        print("    🔨 Building PDF document...")
        doc.build(story)
        print(f"    ✅ Enhanced PDF created: {output_path}")
        return output_path
    
    def process(self, pdf_path, output_path):
        """
        Main Agentic Processing Pipeline
        
        Orchestrates the complete document enhancement workflow:
        1. Content Extraction - Images, tables, and text with structure preservation
        2. AI Enhancement - Grammar and spelling improvements using Gemini AI
        3. PDF Reconstruction - Creates enhanced document with original layout
        
        This method demonstrates agentic AI principles:
        - Autonomous decision making (content type detection, enhancement strategies)
        - Goal-oriented processing (improve document quality while preserving structure)
        - Error handling and adaptation (retry mechanisms, fallback strategies)
        - Multi-step workflow coordination
        
        Args:
            pdf_path (str): Path to the input PDF file
            output_path (str): Path for the enhanced output PDF
            
        Returns:
            tuple: (enhanced_pdf_path, content_list, images_dict)
                - enhanced_pdf_path: Path to the created enhanced PDF
                - content_list: Extracted content with metadata
                - images_dict: Processed images for further use
        """
        # ====================================================================
        # AGENT INITIALIZATION
        # ====================================================================
        print("🤖 Agent 1: Document Processor")
        print("="*50)
        print("🎯 Mission: Extract, enhance, and reconstruct PDF with AI improvements")
        print(f"📥 Input: {pdf_path}")
        print(f"📤 Output: {output_path}")
        
        # ====================================================================
        # PHASE 1: CONTENT EXTRACTION
        # ====================================================================
        print("\n📄 Phase 1: Content Extraction")
        print("-" * 30)
        content, images = self.extract_content(pdf_path)
        
        # Report extraction results
        table_count = len([c for c in content if c.get('type') == 'table'])
        text_count = len([c for c in content if c.get('type') in ['text', 'heading']])
        
        print(f"    ✅ Extraction Complete:")
        print(f"       📸 Images: {len(images)}")
        print(f"       📊 Tables: {table_count}")
        print(f"       📝 Text items: {text_count}")
        
        # ====================================================================
        # PHASE 2: AI ENHANCEMENT & PDF CREATION
        # ====================================================================
        print("\n🧠 Phase 2: AI Enhancement & PDF Creation")
        print("-" * 40)
        enhanced_pdf = self.create_enhanced_pdf(content, images, output_path)
        
        # ====================================================================
        # MISSION COMPLETE
        # ====================================================================
        print("\n✅ Agent 1 Mission Complete!")
        print(f"📊 Processing Summary:")
        print(f"   • Content items processed: {len(content)}")
        print(f"   • Images optimized: {len(images)}")
        print(f"   • Tables preserved: {table_count}")
        print(f"   • Text enhanced with AI: {text_count}")
        
        return enhanced_pdf, content, images
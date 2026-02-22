# ============================================================================
# AGENT 2: DOCUMENT COMPARATOR - QUALITY ASSURANCE & VALIDATION SYSTEM
# ============================================================================
# This agent validates that the AI-enhanced document maintains the same
# structure and content as the original, ensuring no information is lost
# during the enhancement process.
#
# Key Features:
# - Compares text similarity between original and enhanced documents
# - Validates table structure preservation (row/column counts)
# - Checks image count consistency
# - Provides detailed comparison reports
# - Implements quality gates for document processing pipeline
# ============================================================================

# Import required libraries for document analysis and comparison
import pdfplumber                   # Advanced PDF text/table extraction
from difflib import SequenceMatcher # Text similarity calculation
from PIL import Image               # Image processing (not used but imported)
import io                           # Byte stream handling (not used but imported)
from pypdf import PdfReader         # PDF image extraction and analysis

class DocumentComparatorAgent:
    """
    Agentic AI Document Quality Assurance Agent
    
    This agent serves as a quality control system that autonomously:
    1. Analyzes both original and AI-enhanced documents
    2. Compares structural elements (images, tables, text)
    3. Calculates content similarity metrics
    4. Validates that enhancement preserves document integrity
    5. Provides pass/fail assessment for the enhancement process
    
    The agent operates independently to ensure document quality standards
    are maintained throughout the AI enhancement pipeline.
    """
    
    def __init__(self):
        """
        Initialize the Document Comparator Agent
        
        No special configuration required - this agent uses built-in
        Python libraries for document analysis and comparison.
        """
        pass
    
    def extract_text(self, pdf_path):
        """
        Extract Pure Text Content (Excluding Tables)
        
        Extracts all readable text from the PDF while intelligently filtering
        out table content to avoid duplication during comparison analysis.
        This ensures we're comparing like-with-like content.
        
        Args:
            pdf_path (str): Path to the PDF file to analyze
            
        Returns:
            str: Clean text content with table data removed
        """
        print(f"    📝 Extracting text from {pdf_path.split('/')[-1]}...")
        all_text = []  # Store text from all pages
        
        # Process each page of the PDF
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                # ============================================================
                # PHASE 1: IDENTIFY TABLE CONTENT
                # ============================================================
                # First, extract all tables to identify their content
                tables = page.extract_tables()
                table_cells = set()  # Store all table cell content
                
                if tables:
                    # Collect all text that appears in tables
                    for table in tables:
                        for row in table:
                            for cell in row:
                                if cell and cell.strip():
                                    table_cells.add(cell.strip())
                
                # ============================================================
                # PHASE 2: EXTRACT AND FILTER TEXT
                # ============================================================
                # Extract all text from the page
                page_text = page.extract_text()
                
                if page_text:
                    lines = []  # Store filtered text lines
                    
                    # Process each line of text
                    for line in page_text.split('\n'):
                        line_stripped = line.strip()
                        
                        # Skip empty lines
                        if not line_stripped:
                            continue
                        
                        # Check if this line is part of table content
                        is_table = False
                        for cell in table_cells:
                            # Check for exact matches or partial overlaps
                            if cell in line_stripped or line_stripped in cell:
                                is_table = True
                                break
                        
                        # Only include non-table text
                        if not is_table:
                            lines.append(line_stripped)
                    
                    # Add page text to overall document text
                    if lines:  # Only add if page has non-table text
                        all_text.append('\n'.join(lines))
        
        # Combine all pages into single text string
        final_text = '\n'.join(all_text)
        print(f"       ✅ Extracted {len(final_text)} characters of pure text")
        return final_text
    
    def extract_tables(self, pdf_path):
        """
        Extract All Table Structures from PDF
        
        Identifies and extracts all tabular data from the PDF,
        preserving the exact structure (rows and columns) for
        comparison analysis.
        
        Args:
            pdf_path (str): Path to the PDF file to analyze
            
        Returns:
            list: List of tables, where each table is a list of rows,
                  and each row is a list of cell values
        """
        print(f"    📊 Extracting tables from {pdf_path.split('/')[-1]}...")
        tables = []  # Store all tables from all pages
        
        # Process each page for table content
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                # Extract tables from current page
                page_tables = page.extract_tables()
                
                if page_tables:
                    print(f"       📋 Found {len(page_tables)} tables on page {page_num + 1}")
                    # Add all page tables to master list
                    tables.extend(page_tables)
        
        print(f"       ✅ Total tables extracted: {len(tables)}")
        return tables
    
    def extract_images(self, pdf_path):
        """
        Analyze Image Content in PDF
        
        Counts and analyzes images in the PDF by examining their
        data size. This provides a metric for comparing image
        content between original and enhanced documents.
        
        Args:
            pdf_path (str): Path to the PDF file to analyze
            
        Returns:
            list: List of image data sizes (in bytes) for comparison
        """
        print(f"    📸 Analyzing images in {pdf_path.split('/')[-1]}...")
        images = []  # Store image size data for comparison
        
        # Use PyPDF2 for reliable image extraction
        reader = PdfReader(pdf_path)
        
        # Process each page for images
        for page_num, page in enumerate(reader.pages):
            if hasattr(page, 'images'):
                page_image_count = 0
                
                # Analyze each image on the page
                for img in page.images:
                    try:
                        # Record image data size for comparison
                        image_size = len(img.data)
                        images.append(image_size)
                        page_image_count += 1
                    except Exception as e:
                        # Skip corrupted or unreadable images
                        print(f"         ⚠️ Skipped corrupted image on page {page_num + 1}")
                        continue
                
                if page_image_count > 0:
                    print(f"       📷 Page {page_num + 1}: {page_image_count} images")
        
        print(f"       ✅ Total images analyzed: {len(images)}")
        return images
    
    def compare_structure(self, original_path, ai_path):
        """
        Comprehensive Document Structure Comparison
        
        Performs detailed analysis comparing the original document
        with the AI-enhanced version across multiple dimensions:
        - Text content similarity
        - Table structure preservation
        - Image count consistency
        - Overall document integrity
        
        This method implements quality gates to ensure the AI enhancement
        process maintains document fidelity while improving content quality.
        
        Args:
            original_path (str): Path to the original PDF document
            ai_path (str): Path to the AI-enhanced PDF document
            
        Returns:
            dict: Comprehensive comparison results with metrics and pass/fail status
        """
        # ====================================================================
        # AGENT INITIALIZATION
        # ====================================================================
        print("\n🔍 Agent 2: Document Comparator")
        print("="*50)
        print("🎯 Mission: Validate AI enhancement preserves document structure")
        print(f"📄 Original: {original_path.split('/')[-1]}")
        print(f"🤖 AI Enhanced: {ai_path.split('/')[-1]}")
        
        # ====================================================================
        # PHASE 1: CONTENT EXTRACTION
        # ====================================================================
        print("\n📅 Phase 1: Content Extraction")
        print("-" * 30)
        
        # Extract content from both documents
        orig_text = self.extract_text(original_path)
        ai_text = self.extract_text(ai_path)
        
        orig_tables = self.extract_tables(original_path)
        ai_tables = self.extract_tables(ai_path)
        
        orig_images = self.extract_images(original_path)
        ai_images = self.extract_images(ai_path)
        
        # ====================================================================
        # PHASE 2: COMPARATIVE ANALYSIS
        # ====================================================================
        print("\n📊 Phase 2: Comparative Analysis")
        print("-" * 35)
        
        # ================================================================
        # IMAGE COMPARISON
        # ================================================================
        images_match = len(orig_images) == len(ai_images)
        print(f"\n📸 Image Analysis:")
        print(f"   Original: {len(orig_images)} images")
        print(f"   AI Enhanced: {len(ai_images)} images")
        print(f"   Status: {'✅ MATCH' if images_match else '❌ MISMATCH'}")
        
        # ================================================================
        # TABLE COMPARISON
        # ================================================================
        tables_count_match = len(orig_tables) == len(ai_tables)
        print(f"\n📊 Table Analysis:")
        print(f"   Original: {len(orig_tables)} tables")
        print(f"   AI Enhanced: {len(ai_tables)} tables")
        print(f"   Count Status: {'✅ MATCH' if tables_count_match else '❌ MISMATCH'}")
        
        # Detailed table structure comparison
        tables_structure_match = True
        if tables_count_match and len(orig_tables) > 0:
            print(f"\n   🔍 Detailed Table Structure Analysis:")
            for i, (orig_table, ai_table) in enumerate(zip(orig_tables, ai_tables)):
                # Compare table dimensions (rows x columns)
                orig_rows, orig_cols = len(orig_table), len(orig_table[0]) if orig_table else 0
                ai_rows, ai_cols = len(ai_table), len(ai_table[0]) if ai_table else 0
                
                table_match = (orig_rows == ai_rows) and (orig_cols == ai_cols)
                
                if table_match:
                    print(f"      Table {i+1}: ✅ {orig_rows}x{orig_cols} structure preserved")
                else:
                    print(f"      Table {i+1}: ❌ Structure changed ({orig_rows}x{orig_cols} → {ai_rows}x{ai_cols})")
                    tables_structure_match = False
        else:
            if len(orig_tables) > 0:
                tables_structure_match = False
        
        # ================================================================
        # TEXT SIMILARITY ANALYSIS
        # ================================================================
        print(f"\n📝 Text Similarity Analysis:")
        
        # Calculate text similarity using sequence matching
        similarity = SequenceMatcher(None, orig_text, ai_text).ratio()
        similarity_percent = similarity * 100
        
        print(f"   Text Similarity: {similarity_percent:.1f}%")
        
        # Determine similarity status based on threshold
        if similarity_percent >= 95:
            similarity_status = "✅ EXCELLENT (95%+)"
        elif similarity_percent >= 85:
            similarity_status = "✅ GOOD (85%+)"
        elif similarity_percent >= 70:
            similarity_status = "⚠️ ACCEPTABLE (70%+)"
        else:
            similarity_status = "❌ POOR (<70%)"
        
        print(f"   Status: {similarity_status}")
        
        # ====================================================================
        # PHASE 3: OVERALL ASSESSMENT
        # ====================================================================
        print("\n🏆 Phase 3: Overall Quality Assessment")
        print("-" * 40)
        
        # Define quality gates for overall assessment
        quality_gates = {
            "images_preserved": images_match,
            "table_count_preserved": tables_count_match,
            "table_structure_preserved": tables_structure_match,
            "text_similarity_acceptable": similarity >= 0.85  # 85% threshold
        }
        
        # Calculate overall pass status
        all_gates_passed = all(quality_gates.values())
        
        print(f"\n📋 Quality Gates Assessment:")
        for gate_name, passed in quality_gates.items():
            status = "✅ PASS" if passed else "❌ FAIL"
            gate_display = gate_name.replace('_', ' ').title()
            print(f"   {gate_display}: {status}")
        
        # Final verdict
        print(f"\n{'='*50}")
        if all_gates_passed:
            print("🎉 OVERALL RESULT: ✅ DOCUMENT ENHANCEMENT SUCCESSFUL")
            print("💯 All quality gates passed - structure preserved with AI improvements")
        else:
            print("⚠️ OVERALL RESULT: ❌ QUALITY ISSUES DETECTED")
            print("🔧 Review needed - some structural elements may have been altered")
        print(f"{'='*50}")
        
        # ====================================================================
        # RETURN COMPREHENSIVE RESULTS
        # ====================================================================
        return {
            "images_match": images_match,
            "tables_match": tables_structure_match,
            "text_similarity": similarity,
            "overall_match": all_gates_passed,
            "quality_gates": quality_gates,
            "similarity_percent": similarity_percent,
            "original_stats": {
                "images": len(orig_images),
                "tables": len(orig_tables),
                "text_length": len(orig_text)
            },
            "enhanced_stats": {
                "images": len(ai_images),
                "tables": len(ai_tables),
                "text_length": len(ai_text)
            }
        }

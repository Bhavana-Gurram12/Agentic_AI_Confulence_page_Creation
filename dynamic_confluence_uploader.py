# ============================================================================
# DYNAMIC CONFLUENCE UPLOADER - STANDALONE DOCUMENT PUBLISHING SYSTEM
# ============================================================================
# This is a standalone version of the Confluence publishing system that can
# handle both PDF and DOC/DOCX files without AI enhancement. It provides
# a simpler, direct upload path for users who want basic document publishing.
#
# Key Features:
# - Supports PDF, DOC, and DOCX file formats
# - Direct content extraction without AI enhancement
# - Interactive space and parent page selection
# - Automatic image extraction and upload
# - Table structure preservation
# - Simple HTML generation for Confluence
# ============================================================================

# Import required libraries for file operations, web requests, and document processing
import os                           # File system operations
import json                         # JSON data handling (not actively used)
import requests                     # HTTP requests for Confluence API
import base64                       # Base64 encoding for image data
import io                           # Byte stream handling
import time                         # Time operations (not actively used)
from datetime import datetime       # Timestamp generation
from PIL import Image               # Image processing and manipulation
import google.generativeai as genai # Google AI (imported but not used in this version)
from pypdf import PdfReader         # PDF image extraction
import pdfplumber                   # PDF text and table extraction
from requests.auth import HTTPBasicAuth  # HTTP Basic Authentication
from docx import Document           # Microsoft Word document processing
from docx.shared import Inches      # Word document measurements (not actively used)
import zipfile                      # ZIP file handling for DOCX image extraction

# ============================================================================
# CONFIGURATION SETTINGS
# ============================================================================
# Atlassian Confluence connection settings
# IMPORTANT: Store these in environment variables for security
CONFLUENCE_BASE_URL = os.getenv("CONFLUENCE_BASE_URL", "https://your-domain.atlassian.net")
CONFLUENCE_EMAIL = os.getenv("CONFLUENCE_EMAIL", "your-email@example.com")
CONFLUENCE_API_TOKEN = os.getenv("CONFLUENCE_API_TOKEN", "your-api-token-here")

# Google Gemini AI configuration (available but not used in this version)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "your-gemini-api-key-here")
genai.configure(api_key=GEMINI_API_KEY)

class DynamicConfluenceUploader:
    """
    Standalone Dynamic Document Uploader for Confluence
    
    This class provides a simplified, direct approach to uploading documents
    to Confluence without AI enhancement. It supports multiple file formats
    and provides basic content extraction and formatting.
    
    Supported Features:
    - Multi-format support: PDF, DOC, DOCX
    - Automatic content extraction (text, tables, images)
    - Direct HTML conversion for Confluence
    - Interactive space and page selection
    - Image optimization and upload
    - Error handling and progress reporting
    
    This uploader is ideal for users who want quick document publishing
    without the complexity of AI enhancement pipelines.
    """
    
    def __init__(self, base_url, email, api_token):
        """
        Initialize the Dynamic Confluence Uploader
        
        Sets up authentication and connection parameters for Atlassian Confluence,
        along with optional AI model configuration.
        
        Args:
            base_url (str): Confluence instance URL
            email (str): User email for authentication
            api_token (str): API token for Confluence access
        """
        # Store Confluence connection details
        self.base_url = base_url
        self.auth = HTTPBasicAuth(email, api_token)
        self.headers = {"Content-Type": "application/json"}
        
        # Initialize AI model (available but not used in basic mode)
        self.model = genai.GenerativeModel("gemini-2.5-flash")
        
        print(f"🔗 Dynamic uploader initialized for: {base_url}")
        
    def list_spaces(self):
        """
        Retrieve All Available Confluence Spaces
        
        Queries the Confluence REST API to get a list of all spaces
        that the authenticated user has access to.
        
        Returns:
            list: List of tuples (space_key, space_name) for user selection
        """
        print("    📁 Fetching available Confluence spaces...")
        
        try:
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
            print(f"       ❌ Exception: {str(e)}")
            return []
    
    def list_pages_in_space(self, space_key):
        """
        Retrieve All Pages in Specified Confluence Space
        
        Gets a list of pages within a specific Confluence space,
        useful for selecting parent pages to create document hierarchy.
        
        Args:
            space_key (str): The key identifier of the Confluence space
            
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
                print(f"       ✅ Found {len(pages)} pages")
                return pages
            else:
                print(f"       ❌ Failed to fetch pages: {response.status_code}")
                return []
        except Exception as e:
            print(f"       ❌ Exception: {str(e)}")
            return []
    
    def extract_content(self, file_path):
        """
        Multi-Format Content Extraction Router
        
        Determines the file type and routes to the appropriate extraction method.
        Supports PDF, DOC, and DOCX formats with automatic format detection.
        
        Args:
            file_path (str): Path to the document file
            
        Returns:
            tuple: (content_list, images_dict) containing extracted content and images
            
        Raises:
            ValueError: If file format is not supported
        """
        # Determine file format from extension
        file_ext = os.path.splitext(file_path)[1].lower()
        print(f"    📄 Detected file format: {file_ext.upper()}")
        
        # Route to appropriate extraction method
        if file_ext == '.pdf':
            return self.extract_with_pdfplumber(file_path)
        elif file_ext in ['.doc', '.docx']:
            return self.extract_with_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}. Supported formats: PDF, DOC, DOCX")
    
    def extract_with_docx(self, file_path):
        """
        Extract Content from Microsoft Word Documents (DOC/DOCX)
        
        Processes Word documents to extract text, tables, and embedded images.
        Handles both legacy DOC and modern DOCX formats.
        
        Args:
            file_path (str): Path to the Word document
            
        Returns:
            tuple: (content_list, images_dict) with extracted content and base64-encoded images
        """
        print(f"    📝 Processing Word document: {os.path.basename(file_path)}")
        
        content = []  # Store extracted content items
        images = {}   # Store extracted images as base64 strings
        
        # Load the Word document
        doc = Document(file_path)
        
        # ====================================================================
        # IMAGE EXTRACTION FROM DOCX FILES
        # ====================================================================
        # DOCX files are ZIP archives containing media files
        if file_path.endswith('.docx'):
            print("       📸 Extracting images from DOCX archive...")
            
            try:
                with zipfile.ZipFile(file_path, 'r') as docx_zip:
                    # Find all image files in the media directory
                    img_files = [f for f in docx_zip.namelist() if f.startswith('word/media/')]
                    
                    for i, img_file in enumerate(img_files):
                        try:
                            # Extract and process each image
                            img_data = docx_zip.read(img_file)
                            img_obj = Image.open(io.BytesIO(img_data))
                            
                            # Resize large images for better performance
                            if img_obj.width > 1000 or img_obj.height > 1000:
                                img_obj.thumbnail((800, 600), Image.Resampling.LANCZOS)
                            
                            # Ensure RGB format for consistent display
                            if img_obj.mode != 'RGB':
                                img_obj = img_obj.convert('RGB')
                            
                            # Convert to JPEG and encode as base64
                            buffer = io.BytesIO()
                            img_obj.save(buffer, format='JPEG', quality=85)
                            processed_data = buffer.getvalue()
                            
                            # Store as base64 string for web upload
                            filename = f"doc_img_{i}.jpg"
                            images[filename] = base64.b64encode(processed_data).decode('utf-8')
                            content.append({"type": "image", "filename": filename})
                            
                            print(f"          ✅ Extracted image: {filename}")
                            
                        except Exception as e:
                            print(f"          ⚠️ Skipped corrupted image: {img_file}")
                            continue
                            
            except Exception as e:
                print(f"       ⚠️ Could not extract images: {str(e)}")
        
        # ====================================================================
        # TEXT AND TABLE EXTRACTION
        # ====================================================================
        print("       📊 Extracting tables and text...")
        
        # Process document elements in order
        for element in doc.element.body:
            # ================================================================
            # TABLE PROCESSING
            # ================================================================
            if element.tag.endswith('tbl'):  # Table element
                # Find the corresponding table object
                table = None
                for tbl in doc.tables:
                    if tbl._element == element:
                        table = tbl
                        break
                
                if table:
                    # Extract table data preserving structure
                    table_data = []
                    for row in table.rows:
                        row_data = [cell.text.strip() for cell in row.cells]
                        table_data.append(row_data)
                    
                    if table_data:  # Only add non-empty tables
                        content.append({"type": "table", "rows": table_data})
                        print(f"          ✅ Extracted table with {len(table_data)} rows")
            
            # ================================================================
            # PARAGRAPH PROCESSING
            # ================================================================
            elif element.tag.endswith('p'):  # Paragraph element
                # Find the corresponding paragraph object
                for para in doc.paragraphs:
                    if para._element == element:
                        text = para.text.strip()
                        
                        # Only include meaningful text (not empty or too short)
                        if text and len(text) > 2:
                            content.append({"type": "text", "content": text})
                        break
        
        print(f"       ✅ Extraction complete: {len(content)} content items, {len(images)} images")
        return content, images
    def extract_with_pdfplumber(self, file_path):
        """
        Extract Content from PDF Files Using PDFPlumber
        
        Comprehensive PDF content extraction including images, tables, and text.
        Uses multiple libraries for optimal extraction quality.
        
        Args:
            file_path (str): Path to the PDF file
            
        Returns:
            tuple: (content_list, images_dict) with extracted content and base64-encoded images
        """
        print(f"    📄 Processing PDF: {os.path.basename(file_path)}")
        
        content = []  # Store extracted content items
        images = {}   # Store extracted images as base64 strings
        
        # ====================================================================
        # IMAGE EXTRACTION USING PYPDF
        # ====================================================================
        print("       📸 Extracting images...")
        
        try:
            reader = PdfReader(file_path)
            
            for page_num, page in enumerate(reader.pages):
                try:
                    if hasattr(page, 'images'):
                        for img_idx, img in enumerate(page.images):
                            try:
                                img_data = img.data
                                
                                # Filter out very small images (likely decorative)
                                if len(img_data) > 1000:  # Minimum 1KB
                                    img_obj = Image.open(io.BytesIO(img_data))
                                    
                                    # Resize large images for better performance
                                    if img_obj.width > 1000 or img_obj.height > 1000:
                                        img_obj.thumbnail((800, 600), Image.Resampling.LANCZOS)
                                    
                                    # Ensure RGB format
                                    if img_obj.mode != 'RGB':
                                        img_obj = img_obj.convert('RGB')
                                    
                                    # Convert to JPEG and encode as base64
                                    buffer = io.BytesIO()
                                    img_obj.save(buffer, format='JPEG', quality=85)
                                    processed_data = buffer.getvalue()
                                    
                                    # Check file size limit (3MB for Confluence)
                                    if len(processed_data) < 3 * 1024 * 1024:
                                        filename = f"img_p{page_num + 1}_{img_idx}.jpg"
                                        images[filename] = base64.b64encode(processed_data).decode('utf-8')
                                        content.append({"type": "image", "filename": filename})
                                        
                                        print(f"          ✅ Extracted: {filename}")
                                    else:
                                        print(f"          ⚠️ Skipped large image on page {page_num + 1}")
                                        
                            except Exception as e:
                                print(f"          ⚠️ Skipped corrupted image on page {page_num + 1}")
                                continue
                except Exception as e:
                    # Skip pages with image extraction issues
                    continue
                    
        except Exception as e:
            print(f"       ⚠️ Image extraction failed: {str(e)}")
        
        # ====================================================================
        # TABLE AND TEXT EXTRACTION USING PDFPLUMBER
        # ====================================================================
        print("       📊 Extracting tables and text...")
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    # ========================================================
                    # TABLE EXTRACTION
                    # ========================================================
                    tables = page.extract_tables()
                    if tables:
                        for table_idx, table in enumerate(tables):
                            if table and len(table) > 0:
                                content.append({"type": "table", "rows": table})
                                print(f"          ✅ Extracted table on page {page_num + 1}")
                    
                    # ========================================================
                    # TEXT EXTRACTION
                    # ========================================================
                    text = page.extract_text()
                    if text:
                        # Process text line by line
                        for line in text.split('\n'):
                            line_stripped = line.strip()
                            
                            # Only include meaningful text lines
                            if line_stripped and len(line_stripped) > 2:
                                content.append({"type": "text", "content": line_stripped})
                                
        except Exception as e:
            print(f"       ⚠️ Text/table extraction failed: {str(e)}")
        
        print(f"       ✅ PDF extraction complete: {len(content)} content items, {len(images)} images")
        return content, images
    
    def generate_exact_html(self, content, images):
        """Generate exact HTML - no AI, no extra content"""
        html = ""
        table_texts = set()
        
        # Collect table text to avoid duplicates
        for item in content:
            if item["type"] == "table":
                for row in item["rows"]:
                    for cell in row:
                        if cell:
                            table_texts.add(cell.strip())
        
        title_added = False
        for item in content:
            if item["type"] == "image":
                html += f'<p style="text-align:center"><ac:image ac:width="700"><ri:attachment ri:filename="{item["filename"]}"/></ac:image></p>\n'
            elif item["type"] == "table":
                html += '<table style="border-collapse:collapse;width:100%;border:1px solid #000">\n<tbody>\n'
                for row in item["rows"]:
                    html += '<tr>\n'
                    for cell in row:
                        html += f'<td style="border:1px solid #000;padding:8px">{cell or ""}</td>\n'
                    html += '</tr>\n'
                html += '</tbody>\n</table>\n<p><br/></p>\n'
            elif item["type"] == "text":
                text = item["content"]
                if text not in table_texts:
                    if not title_added:
                        html += f"<h1>{text}</h1>\n"
                        title_added = True
                    else:
                        html += f"<p>{text}</p>\n"
        return html
    
    def create_page(self, space_key, title, html_content, parent_id=None):
        """Create page in Confluence"""
        url = f"{self.base_url}/wiki/rest/api/content"
        
        payload = {
            "type": "page",
            "title": title,
            "space": {"key": space_key},
            "body": {"storage": {"value": html_content, "representation": "storage"}}
        }
        
        if parent_id:
            payload["ancestors"] = [{"id": parent_id}]
        
        response = requests.post(url, auth=self.auth, headers=self.headers, json=payload)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error: {response.status_code} - {response.text}")
            return None
    
    def upload_attachment(self, page_id, filename, file_data):
        """Upload image attachment"""
        url = f"{self.base_url}/wiki/rest/api/content/{page_id}/child/attachment"
        headers = {"X-Atlassian-Token": "nocheck"}
        files = {'file': (filename, file_data, 'image/jpeg')}
        response = requests.post(url, auth=self.auth, headers=headers, files=files)
        return response.status_code == 200
    
    def process(self, file_path, space_key, parent_id=None):
        """Main process - supports PDF and DOC/DOCX"""
        print("🚀 Dynamic Confluence Uploader")
        print("="*50)
        
        file_ext = os.path.splitext(file_path)[1].lower()
        print(f"\n📄 Processing {file_ext.upper()} file...")
        
        # Extract
        content, images = self.extract_content(file_path)
        print(f"✓ Found {len(images)} images, {len([c for c in content if c['type']=='table'])} tables")
        
        # Generate exact HTML
        print("\n📝 Generating HTML...")
        html = self.generate_exact_html(content, images)
        print(f"✓ Generated {len(html)} chars")
        
        # Create page
        print(f"\n☁️ Creating page in space '{space_key}'...")
        title = f"Document - {datetime.now().strftime('%Y%m%d_%H%M%S')}"
        page = self.create_page(space_key, title, html, parent_id)
        
        if not page:
            return None
        
        page_id = page['id']
        print(f"✓ Page created: {page_id}")
        
        # Upload images
        print("\n📸 Uploading images...")
        for filename, img_data in images.items():
            img_bytes = base64.b64decode(img_data)
            if self.upload_attachment(page_id, filename, img_bytes):
                print(f"✓ {filename}")
        
        page_url = f"{self.base_url}/wiki/spaces/{space_key}/pages/{page_id}"
        print(f"\n✅ SUCCESS: {page_url}")
        return page_url

# Interactive usage
if __name__ == "__main__":
    uploader = DynamicConfluenceUploader(CONFLUENCE_BASE_URL, CONFLUENCE_EMAIL, CONFLUENCE_API_TOKEN)
    
    # List spaces
    print("📁 Available Spaces:")
    spaces = uploader.list_spaces()
    for i, (key, name) in enumerate(spaces):
        print(f"  {i+1}. {key} - {name}")
    
    space_choice = input("\nSelect space number (or press Enter for 'DOC'): ").strip()
    space_key = spaces[int(space_choice)-1][0] if space_choice else "DOC"
    
    # List pages (optional parent)
    print(f"\n📄 Pages in '{space_key}':")
    pages = uploader.list_pages_in_space(space_key)
    print("  0. No parent (root level)")
    for i, (pid, title) in enumerate(pages[:10]):
        print(f"  {i+1}. {title}")
    
    parent_choice = input("\nSelect parent page number (or 0 for root): ").strip()
    parent_id = pages[int(parent_choice)-1][0] if parent_choice and parent_choice != "0" else None
    
    # Process document
    pdf_file = r"C:/Users/gurram.bhavana_istee/Desktop/LLM/MODEL SELECTION TECHNIQUES.pdf"
    uploader.process(pdf_file, space_key, parent_id)

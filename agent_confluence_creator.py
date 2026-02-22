# ============================================================================
# AGENT 3: CONFLUENCE CREATOR - CLOUD PUBLISHING & COLLABORATION SYSTEM
# ============================================================================
# This agent handles the final stage of the document processing pipeline by
# converting enhanced content into Confluence pages with proper formatting,
# image attachments, and collaborative features.
#
# Key Features:
# - Converts extracted content to Confluence-compatible HTML
# - Uploads images as attachments with proper referencing
# - Creates structured pages with tables, headings, and text
# - Integrates with Atlassian Confluence REST API
# - Supports parent-child page hierarchies
# ============================================================================

# Import required libraries for web requests and data handling
import base64                       # For encoding image data
import io                           # For handling byte streams
import requests                     # For HTTP requests to Confluence API
from requests.auth import HTTPBasicAuth  # For API authentication

class ConfluenceCreatorAgent:
    """
    Agentic AI Confluence Publishing Agent
    
    This agent autonomously handles the publication of enhanced documents
    to Atlassian Confluence, providing:
    1. Intelligent content conversion to Confluence HTML format
    2. Automated image upload and attachment management
    3. Structured page creation with proper hierarchy
    4. Error handling and retry mechanisms for API operations
    5. Professional formatting for tables, headings, and content
    
    The agent operates independently to transform processed document content
    into collaborative, web-accessible Confluence pages.
    """
    
    def __init__(self, base_url, email, api_token):
        """
        Initialize the Confluence Creator Agent
        
        Sets up authentication and connection parameters for Atlassian Confluence.
        
        Args:
            base_url (str): Base URL of your Confluence instance (e.g., 'https://yourorg.atlassian.net')
            email (str): Email address for Confluence account
            api_token (str): API token for authentication (generated in Atlassian account settings)
        """
        # Store Confluence connection details
        self.base_url = base_url
        # Set up HTTP Basic Authentication for Confluence API
        self.auth = HTTPBasicAuth(email, api_token)
        
        print(f"    🔗 Confluence Agent initialized for: {base_url}")
    
    def content_to_html(self, content, images):
        """
        Convert Extracted Content to Confluence HTML Format
        
        Transforms the structured content extracted from PDFs into
        Confluence-compatible HTML with proper formatting, styling,
        and image references.
        
        Args:
            content (list): List of content items with type and metadata
            images (dict): Dictionary of image objects for reference
            
        Returns:
            str: Confluence-compatible HTML string
        """
        print("    📝 Converting content to Confluence HTML...")
        html = ""  # Build HTML string progressively
        
        # Sort content by page and order to maintain document flow
        sorted_content = sorted(content, key=lambda x: (x.get('page', 0), x.get('order', 0)))
        
        # Process each content item based on its type
        for item in sorted_content:
            # ================================================================
            # IMAGE PROCESSING
            # ================================================================
            if item["type"] == "image":
                # Create Confluence image macro with proper attachment reference
                # Use the structured format that Confluence expects
                html += f'''<p style="text-align:center">
                    <ac:image ac:width="600">
                        <ri:attachment ri:filename="{item["filename"]}"/>
                    </ac:image>
                </p>
'''
            
            # ================================================================
            # TABLE PROCESSING
            # ================================================================
            elif item["type"] == "table":
                # Create professional HTML table with Confluence styling
                html += '<table style="border-collapse:collapse;width:100%;border:1px solid #ddd">\n<tbody>\n'
                
                # Process each row in the table
                for row_idx, row in enumerate(item["rows"]):
                    html += '<tr>\n'
                    
                    # Process each cell in the row
                    for cell in row:
                        # Define cell styling
                        style = 'border:1px solid #ddd;padding:8px;'
                        
                        # Special styling for header row (first row)
                        if row_idx == 0:
                            style += 'background:#f0f0f0;font-weight:bold;'
                        
                        # Add cell with content (handle empty cells)
                        cell_content = cell or ""  # Use empty string if cell is None
                        html += f'<td style="{style}">{cell_content}</td>\n'
                    
                    html += '</tr>\n'
                
                # Close table and add spacing
                html += '</tbody>\n</table>\n<p><br/></p>\n'
            
            # ================================================================
            # HEADING PROCESSING
            # ================================================================
            elif item["type"] == "heading":
                # Create Confluence heading (H2 level for good hierarchy)
                html += f'<h2>{item["content"]}</h2>\n'
            
            # ================================================================
            # TEXT PROCESSING
            # ================================================================
            elif item["type"] == "text":
                # Create standard paragraph
                html += f'<p>{item["content"]}</p>\n'
            
            # ================================================================
            # SPACING ELEMENTS
            # ================================================================
            elif item["type"] == "space":
                # Add extra spacing between content sections
                html += '<p><br/></p>\n'
        
        print(f"       ✅ Generated {len(html)} characters of HTML")
        return html
    
    def create_page(self, space_key, title, html_content, parent_id=None):
        """
        Create New Confluence Page with Content
        
        Uses the Confluence REST API to create a new page with the provided
        HTML content, optionally placing it under a parent page.
        
        Args:
            space_key (str): Confluence space identifier (e.g., 'DOC', 'TEAM')
            title (str): Page title as it will appear in Confluence
            html_content (str): Confluence-compatible HTML content
            parent_id (str, optional): ID of parent page for hierarchy
            
        Returns:
            dict: Confluence page object with ID and metadata, or None if failed
        """
        print(f"    📄 Creating Confluence page: '{title}'...")
        
        # Confluence REST API endpoint for content creation
        url = f"{self.base_url}/wiki/rest/api/content"
        
        # ====================================================================
        # BUILD PAGE PAYLOAD
        # ====================================================================
        # Construct the page creation request payload
        payload = {
            "type": "page",                    # Content type (page vs blog post)
            "title": title,                   # Page title
            "space": {"key": space_key},      # Target Confluence space
            "body": {                         # Page content
                "storage": {                  # Confluence storage format
                    "value": html_content,    # HTML content
                    "representation": "storage"  # Content format type
                }
            }
        }
        
        # Add parent page relationship if specified
        if parent_id:
            payload["ancestors"] = [{"id": parent_id}]
            print(f"       📁 Setting parent page: {parent_id}")
        
        # ====================================================================
        # EXECUTE API REQUEST
        # ====================================================================
        try:
            # Send POST request to create the page
            response = requests.post(
                url, 
                auth=self.auth,
                headers={"Content-Type": "application/json"},
                json=payload
            )
            
            # Check if page creation was successful
            if response.status_code == 200:
                page_data = response.json()
                print(f"       ✅ Page created successfully (ID: {page_data['id']})")
                return page_data
            else:
                # Log error details for debugging
                print(f"       ❌ Page creation failed: {response.status_code}")
                print(f"          Error details: {response.text}")
                return None
                
        except Exception as e:
            print(f"       ❌ Exception during page creation: {str(e)}")
            return None
    
    def upload_image(self, page_id, filename, img_obj):
        """
        Upload Image as Confluence Page Attachment
        
        Converts PIL Image object to JPEG format and uploads it as an
        attachment to the specified Confluence page.
        
        Args:
            page_id (str): Confluence page ID to attach image to
            filename (str): Filename for the attachment
            img_obj (PIL.Image): PIL Image object to upload
            
        Returns:
            bool: True if upload successful, False otherwise
        """
        print(f"       📸 Uploading image: {filename}...")
        
        # Confluence attachment API endpoint
        url = f"{self.base_url}/wiki/rest/api/content/{page_id}/child/attachment"
        
        try:
            # ================================================================
            # IMAGE PROCESSING
            # ================================================================
            # Convert PIL Image to JPEG bytes for upload
            img_buffer = io.BytesIO()
            
            # Ensure image is in RGB mode for JPEG
            if img_obj.mode != 'RGB':
                img_obj = img_obj.convert('RGB')
            
            # Save with high quality and optimize for web
            img_obj.save(img_buffer, format='JPEG', quality=90, optimize=True)
            img_buffer.seek(0)  # Reset buffer position for reading
            
            # Validate image size
            if img_buffer.getbuffer().nbytes == 0:
                print(f"          ❌ Image is empty: {filename}")
                return False
            
            # ================================================================
            # UPLOAD REQUEST
            # ================================================================
            # Prepare file upload data
            files = {'file': (filename, img_buffer, 'image/jpeg')}
            
            # Send upload request with special Confluence headers
            response = requests.post(
                url, 
                auth=self.auth,
                headers={"X-Atlassian-Token": "nocheck"},  # Required for file uploads
                files=files
            )
            
            # Check upload success
            if response.status_code == 200:
                print(f"          ✅ Upload successful")
                return True
            else:
                print(f"          ❌ Upload failed: {response.status_code}")
                print(f"          Error: {response.text}")
                return False
                
        except Exception as e:
            print(f"          ❌ Upload exception: {str(e)}")
            return False
    
    def create_confluence_page(self, content, images, space_key, title, parent_id=None):
        """
        Complete Confluence Page Creation Pipeline
        
        Orchestrates the entire process of creating a Confluence page:
        1. Create placeholder page first
        2. Upload all images as attachments
        3. Update page with final HTML content that references uploaded images
        4. Return the final page URL for access
        
        This method demonstrates agentic AI principles by autonomously
        managing the complete publication workflow with error handling
        and progress reporting.
        
        Args:
            content (list): Extracted and enhanced content items
            images (dict): Dictionary of processed images
            space_key (str): Target Confluence space
            title (str): Page title
            parent_id (str, optional): Parent page ID for hierarchy
            
        Returns:
            str: URL of created Confluence page, or None if failed
        """
        # ====================================================================
        # AGENT INITIALIZATION
        # ====================================================================
        print("\n☁️ Agent 3: Confluence Creator")
        print("="*50)
        print("🎯 Mission: Publish enhanced document to Confluence")
        print(f"📄 Page Title: {title}")
        print(f"📁 Target Space: {space_key}")
        if parent_id:
            print(f"📂 Parent Page: {parent_id}")
        
        # ====================================================================
        # PHASE 1: CREATE PLACEHOLDER PAGE
        # ====================================================================
        print("\n📄 Phase 1: Create Placeholder Page")
        print("-" * 35)
        
        # Create initial page with minimal content
        placeholder_html = "<p>Loading content...</p>"
        page = self.create_page(space_key, title, placeholder_html, parent_id)
        
        if not page:
            print("    ❌ Page creation failed - aborting process")
            return None
        
        page_id = page['id']
        print(f"    ✅ Placeholder page created with ID: {page_id}")
        
        # ====================================================================
        # PHASE 2: IMAGE UPLOAD
        # ====================================================================
        if images:
            print(f"\n📸 Phase 2: Image Upload ({len(images)} images)")
            print("-" * 35)
            
            successful_uploads = 0
            
            # Upload each image as an attachment BEFORE creating final content
            for filename, img_obj in images.items():
                if self.upload_image(page_id, filename, img_obj):
                    successful_uploads += 1
            
            print(f"    ✅ Images uploaded: {successful_uploads}/{len(images)}")
            
            if successful_uploads < len(images):
                print(f"    ⚠️ Some images failed to upload - page may have missing images")
        else:
            print("\n📸 Phase 2: No images to upload")
        
        # ====================================================================
        # PHASE 3: CONTENT CONVERSION AND PAGE UPDATE
        # ====================================================================
        print("\n📝 Phase 3: Final Content Update")
        print("-" * 32)
        
        # Convert extracted content to Confluence HTML (now that images are uploaded)
        html = self.content_to_html(content, images)
        
        # Report conversion statistics
        content_stats = {
            'images': len([c for c in content if c.get('type') == 'image']),
            'tables': len([c for c in content if c.get('type') == 'table']),
            'headings': len([c for c in content if c.get('type') == 'heading']),
            'text_blocks': len([c for c in content if c.get('type') == 'text'])
        }
        
        print(f"    ✅ Content converted:")
        for content_type, count in content_stats.items():
            if count > 0:
                print(f"       • {content_type.replace('_', ' ').title()}: {count}")
        
        # Update the page with final content
        if not self.update_page_content(page_id, title, html):
            print("    ⚠️ Failed to update page content, but page exists with images")
        
        # ====================================================================
        # MISSION COMPLETE
        # ====================================================================
        # Generate the final page URL
        page_url = f"{self.base_url}/wiki/spaces/{space_key}/pages/{page_id}"
        
        print("\n✅ Agent 3 Mission Complete!")
        print(f"📊 Publication Summary:")
        print(f"   • Page created: {title}")
        print(f"   • Content items: {len(content)}")
        print(f"   • Images attached: {len(images)}")
        print(f"   • Space: {space_key}")
        print(f"\n🔗 Access your page: {page_url}")
        
        return page_url
    
    def update_page_content(self, page_id, title, html_content):
        """
        Update Existing Confluence Page Content
        
        Updates an existing page with new HTML content while preserving
        the page ID and maintaining version history.
        
        Args:
            page_id (str): Confluence page ID to update
            title (str): Page title (must match existing title)
            html_content (str): New HTML content for the page
            
        Returns:
            bool: True if update successful, False otherwise
        """
        print(f"    🔄 Updating page content...")
        
        try:
            # Get current page version for update
            get_url = f"{self.base_url}/wiki/rest/api/content/{page_id}"
            response = requests.get(get_url, auth=self.auth)
            
            if response.status_code != 200:
                print(f"       ❌ Failed to get current page version: {response.status_code}")
                return False
            
            current_page = response.json()
            current_version = current_page['version']['number']
            
            # Prepare update payload
            update_url = f"{self.base_url}/wiki/rest/api/content/{page_id}"
            payload = {
                "version": {"number": current_version + 1},
                "title": title,
                "type": "page",
                "body": {
                    "storage": {
                        "value": html_content,
                        "representation": "storage"
                    }
                }
            }
            
            # Send update request
            response = requests.put(
                update_url,
                auth=self.auth,
                headers={"Content-Type": "application/json"},
                json=payload
            )
            
            if response.status_code == 200:
                print(f"       ✅ Page content updated successfully")
                return True
            else:
                print(f"       ❌ Page update failed: {response.status_code}")
                print(f"          Error: {response.text}")
                return False
                
        except Exception as e:
            print(f"       ❌ Exception during page update: {str(e)}")
            return False

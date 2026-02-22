from flask import Flask, request, jsonify
import requests
import json
from app import orchestrator

app = Flask(__name__)

@app.route('/teams-webhook', methods=['POST'])
def teams_webhook():
    """Handle Teams webhook for file uploads"""
    try:
        data = request.json
        
        # Extract file URL from Teams message
        if 'attachments' in data and data['attachments']:
            attachment = data['attachments'][0]
            if attachment.get('contentType') == 'application/pdf':
                file_url = attachment.get('contentUrl')
                
                # Download PDF from Teams
                response = requests.get(file_url)
                if response.status_code == 200:
                    # Save temporarily
                    temp_path = f"temp_{attachment['name']}"
                    with open(temp_path, 'wb') as f:
                        f.write(response.content)
                    
                    # Process with orchestrator
                    confluence_url = orchestrator.autonomous_process(temp_path)
                    
                    # Clean up
                    import os
                    os.remove(temp_path)
                    
                    # Send response back to Teams
                    if confluence_url:
                        return jsonify({
                            'type': 'message',
                            'text': f'✅ PDF processed successfully! View at: {confluence_url}'
                        })
                    else:
                        return jsonify({
                            'type': 'message',
                            'text': '❌ Failed to process PDF'
                        })
        
        return jsonify({'message': 'No PDF attachment found'}), 400
        
    except Exception as e:
        return jsonify({
            'type': 'message',
            'text': f'❌ Error: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
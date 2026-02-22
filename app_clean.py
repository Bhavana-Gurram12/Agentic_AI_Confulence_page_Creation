from flask import Flask, request, jsonify
import os
from werkzeug.utils import secure_filename
from orchestrator import AgenticOrchestrator

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Create uploads directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize orchestrator
orchestrator = AgenticOrchestrator()

@app.route('/process-pdf', methods=['POST'])
def process_pdf():
    """Process PDF and create Confluence page"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process with orchestrator
        confluence_url = orchestrator.autonomous_process(filepath)
        
        # Clean up uploaded file
        os.remove(filepath)
        
        if confluence_url:
            return jsonify({
                'success': True,
                'confluence_url': confluence_url,
                'message': 'PDF processed successfully'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to process PDF'
            }), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/', methods=['GET'])
def home():
    """API status"""
    return jsonify({'status': 'API ready for Teams integration'})

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
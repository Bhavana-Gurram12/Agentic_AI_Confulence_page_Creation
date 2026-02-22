from flask import Flask, request, jsonify, Response, render_template
from flask_cors import CORS
import os
import json
import time
from werkzeug.utils import secure_filename
from orchestrator import AgenticOrchestrator

app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = 'uploads'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
orchestrator = AgenticOrchestrator()

@app.route('/get-spaces', methods=['GET'])
def get_spaces():
    try:
        spaces = orchestrator.list_spaces()
        return jsonify({
            'success': True,
            'spaces': [{'key': key, 'name': name} for key, name in spaces]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get-pages/<space_key>', methods=['GET'])
def get_pages(space_key):
    try:
        pages = orchestrator.list_pages(space_key)
        return jsonify({
            'success': True,
            'pages': [{'id': pid, 'title': title} for pid, title in pages]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/process-pdf-stream', methods=['POST'])
def process_pdf_stream():
    def generate():
        try:
            if 'file' not in request.files:
                yield f"data: {json.dumps({'error': 'No file provided'})}\n\n"
                return
            
            file = request.files['file']
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            page_title = request.form.get('page_title', '')
            space_key = request.form.get('space', '')
            parent_id = request.form.get('parent_id', None)
            
            yield f"data: {json.dumps({'step': 'upload', 'message': 'PDF uploaded successfully'})}\n\n"
            
            if page_title and space_key:
                yield f"data: {json.dumps({'step': 'agent1_start', 'message': 'Agent 1: Starting document processing'})}\n\n"
                enhanced_pdf, content, images = orchestrator.agent1.process(filepath, f"enhanced_{filename}")
                yield f"data: {json.dumps({'step': 'agent1_done', 'message': 'Agent 1: Processing complete'})}\n\n"
                
                yield f"data: {json.dumps({'step': 'agent2_start', 'message': 'Agent 2: Quality validation'})}\n\n"
                orchestrator.agent2.compare_structure(filepath, enhanced_pdf)
                yield f"data: {json.dumps({'step': 'agent2_done', 'message': 'Agent 2: Validation complete'})}\n\n"
                
                yield f"data: {json.dumps({'step': 'agent3_start', 'message': 'Agent 3: Publishing to Confluence'})}\n\n"
                confluence_url = orchestrator.agent3.create_confluence_page(content, images, space_key, page_title, parent_id)
                yield f"data: {json.dumps({'step': 'agent3_done', 'message': 'Agent 3: Published successfully'})}\n\n"
            else:
                confluence_url = orchestrator.autonomous_process(filepath)
            
            if os.path.exists(filepath):
                os.remove(filepath)
            
            if confluence_url:
                yield f"data: {json.dumps({'step': 'complete', 'confluence_url': confluence_url, 'success': True})}\n\n"
            else:
                yield f"data: {json.dumps({'step': 'error', 'message': 'Processing failed', 'success': False})}\n\n"
                
        except Exception as e:
            yield f"data: {json.dumps({'step': 'error', 'message': str(e), 'success': False})}\n\n"
    
    return Response(generate(), mimetype='text/event-stream')

@app.route('/process-pdf', methods=['POST'])
def process_pdf():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Get custom page title from request
        page_title = request.form.get('page_title', '')
        space_key = request.form.get('space', '')
        parent_id = request.form.get('parent_id', None)
        
        print("\n" + "="*60)
        print("🚀 AGENTIC AI ORCHESTRATOR - PROCESSING STARTED")
        print("="*60)
        print(f"📄 File: {filename}")
        if page_title:
            print(f"🏷️ Custom Title: {page_title}")
        
        # Process with custom title if provided
        if page_title and space_key:
            from datetime import datetime
            enhanced_pdf, content, images = orchestrator.agent1.process(
                filepath, 
                f"enhanced_{filename}"
            )
            
            orchestrator.agent2.compare_structure(filepath, enhanced_pdf)
            
            confluence_url = orchestrator.agent3.create_confluence_page(
                content, 
                images, 
                space_key, 
                page_title, 
                parent_id
            )
        else:
            # Use autonomous processing
            confluence_url = orchestrator.autonomous_process(filepath)
        
        if os.path.exists(filepath):
            os.remove(filepath)
        
        if confluence_url:
            print("\n" + "="*60)
            print("✅ SUCCESS - CONFLUENCE PAGE CREATED")
            print("="*60)
            print(f"🔗 URL: {confluence_url}")
            print("="*60 + "\n")
            
            return jsonify({
                'success': True,
                'confluence_url': confluence_url,
                'message': 'PDF processed successfully'
            })
        else:
            print("\n" + "="*60)
            print("❌ PROCESSING FAILED")
            print("="*60 + "\n")
            
            return jsonify({
                'success': False,
                'message': 'Processing failed - check console for details'
            }), 500
            
    except Exception as e:
        print(f"\n❌ API ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/', methods=['GET'])
def home():
    with open('index.html', 'r', encoding='utf-8') as f:
        content = f.read()
    response = app.response_class(
        response=content,
        status=200,
        mimetype='text/html'
    )
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route('/script.js', methods=['GET'])
def serve_script():
    with open('script.js', 'r', encoding='utf-8') as f:
        content = f.read()
    response = app.response_class(
        response=content,
        status=200,
        mimetype='application/javascript'
    )
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return response

@app.route('/style.css', methods=['GET'])
def serve_style():
    with open('style.css', 'r', encoding='utf-8') as f:
        content = f.read()
    response = app.response_class(
        response=content,
        status=200,
        mimetype='text/css'
    )
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return response

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    # Debug mode disabled to prevent auto-reload popup
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
import os
from flask import Flask, render_template, request, jsonify
from config import Config
from models.database_models import db, Scans, Files, DuplicateGroups
from services.file_scanner import start_scan, get_scan_status
from services.file_manager import delete_files_safely
from services.storage_analyzer import analyze_storage

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)

# Create tables if they don't exist
with app.app_context():
    try:
        db.create_all()
        print("Database schema initialized.")
    except Exception as e:
        print(f"Error initializing database: {e}")

# ---------- HTML Routes ----------

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/scan-files')
def scan_files():
    return render_template('settings.html')

@app.route('/duplicates-view')
def duplicates_view():
    return render_template('duplicates.html')

@app.route('/storage-view')
def storage_view():
    return render_template('storage.html')

# ---------- API Edpoints ----------

@app.route('/api/scan/start', methods=['POST'])
def api_scan_start():
    data = request.json
    paths = data.get('paths', [])
    if not paths:
        return jsonify({'error': 'No paths provided'}), 400
    
    # In a real app, validate paths against allowed directories
    scan_id = start_scan(app, paths)
    return jsonify({'scan_id': scan_id, 'message': 'Scan started'})

@app.route('/api/scan/status/<int:scan_id>', methods=['GET'])
def api_scan_status(scan_id):
    status = get_scan_status(scan_id)
    if status.get('status') == 'not_found':
        return jsonify({'error': 'Scan not found'}), 404
    return jsonify(status)

@app.route('/api/duplicates', methods=['GET'])
def api_duplicates():
    # Get the latest completed scan
    last_scan = Scans.query.filter_by(status='completed').order_by(Scans.scan_id.desc()).first()
    if not last_scan:
        return jsonify({'groups': []})
        
    groups = DuplicateGroups.query.filter_by(scan_id=last_scan.scan_id).all()
    
    response = []
    for g in groups:
        files = Files.query.filter_by(file_hash=g.file_hash, scan_id=last_scan.scan_id, status='active').all()
        
        # Only return groups that still have at least 2 active files
        if len(files) > 1:
            file_data = []
            for f in files:
                file_data.append({
                    'id': f.file_id,
                    'path': f.file_path,
                    'size': f.file_size,
                    'type': f.file_type
                })
            
            response.append({
                'group_id': g.group_id,
                'hash': g.file_hash,
                'files': file_data
            })
            
    return jsonify({'groups': response})

@app.route('/api/delete-files', methods=['POST'])
def api_delete_files():
    data = request.json
    file_ids = data.get('file_ids', [])
    if not file_ids:
        return jsonify({'error': 'No file IDs provided'}), 400
        
    results = delete_files_safely(file_ids)
    return jsonify({'results': results, 'message': f"Successfully recycled {len(results.get('success', []))} files."})

@app.route('/api/storage-analysis', methods=['GET'])
def api_storage_analysis():
    analysis = analyze_storage()
    return jsonify(analysis)

@app.route('/api/schedule-scan', methods=['POST'])
def api_schedule_scan():
    # Placeholder for scheduled scanning logic
    data = request.json
    # Logic to setup python-schedule
    return jsonify({'message': 'Schedule saved (Not completely implemented)'})

if __name__ == '__main__':
    # Using threaded=True for better concurrent handling
    app.run(debug=True, threaded=True, host='0.0.0.0', port=5001)

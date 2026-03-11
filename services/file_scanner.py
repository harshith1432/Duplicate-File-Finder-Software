import os
import threading
from models.database_models import db, Scans, Files, DuplicateGroups
from services.duplicate_detector import detect_duplicates

# Global state to track progress of background scans (in-memory for simplicity)
# In production, use Redis or a DB table for this
scan_progress = {}

def get_file_type(filename):
    if '.' not in filename:
        return 'unknown'
    return filename.rsplit('.', 1)[-1].lower()

def scan_directory_task(app, scan_id, paths, exclude_dirs=None):
    """
    Background task to scan directories and populate the database.
    Requires app context to use SQLAlchemy.
    """
    if exclude_dirs is None:
        exclude_dirs = ['.git', 'node_modules', 'venv', '__pycache__', '.recycle_bin']

    scan_progress[scan_id] = {
        'status': 'scanning',
        'files_processed': 0,
        'current_phase': 'Finding files'
    }

    with app.app_context():
        scan_record = Scans.query.get(scan_id)
        if not scan_record:
            scan_progress[scan_id]['status'] = 'error'
            scan_progress[scan_id]['error'] = 'Scan record not found'
            return

        all_files_info = []

        try:
            for path in paths:
                if not os.path.exists(path):
                    continue
                
                for root, dirs, files in os.walk(path):
                    # Exclude standard directories in-place
                    dirs[:] = [d for d in dirs if d not in exclude_dirs]
                    
                    for filename in files:
                        full_path = os.path.join(root, filename)
                        try:
                            file_size = os.path.getsize(full_path)
                            file_type = get_file_type(filename)
                            
                            # Create DB record for level 1 (size, path)
                            file_record = Files(
                                file_path=full_path,
                                file_size=file_size,
                                file_type=file_type,
                                scan_id=scan_id
                            )
                            db.session.add(file_record)
                            db.session.flush() # To get the auto-generated ID
                            
                            all_files_info.append({
                                'id': file_record.file_id,
                                'path': file_record.file_path,
                                'size': file_record.file_size
                            })
                            
                            scan_progress[scan_id]['files_processed'] += 1
                        except FileNotFoundError:
                            pass # File might have been deleted during scan
                        except Exception as e:
                            print(f"Error reading file {full_path}: {e}")

            db.session.commit()
            
            # Now run the duplicate detection engine
            scan_progress[scan_id]['current_phase'] = 'Detecting duplicates'
            duplicate_groups = detect_duplicates(all_files_info)
            
            duplicates_count = 0
            wasted_bytes = 0
            
            # Save duplicate groups to DB
            for group in duplicate_groups:
                files_in_group = Files.query.filter(Files.file_id.in_(group['files'])).all()
                if not files_in_group or len(files_in_group) < 2:
                    continue
                
                # We assume the first file is the "original", others are duplicates
                # and contribute to wasted space
                file_size = files_in_group[0].file_size
                wasted_bytes += file_size * (len(files_in_group) - 1)
                duplicates_count += (len(files_in_group) - 1)
                
                db_group = DuplicateGroups(
                    file_hash=group['hash'],
                    scan_id=scan_id
                )
                db.session.add(db_group)
                db.session.flush()
                
                # Update files with their hash and save
                for f in files_in_group:
                    f.file_hash = group['hash']
            
            scan_record.total_files = len(all_files_info)
            scan_record.duplicates_found = duplicates_count
            scan_record.space_wasted = wasted_bytes
            scan_record.status = 'completed'
            db.session.commit()
            
            scan_progress[scan_id]['status'] = 'completed'
            scan_progress[scan_id]['current_phase'] = 'Done'
            
        except Exception as e:
            db.session.rollback()
            scan_progress[scan_id]['status'] = 'error'
            scan_progress[scan_id]['error'] = str(e)
            scan_record.status = 'failed'
            try:
                db.session.commit()
            except:
                pass
            print(f"Scan error: {e}")

def start_scan(app, paths):
    """Initializes scan and starts background thread."""
    with app.app_context():
        scan = Scans(status='starting')
        db.session.add(scan)
        db.session.commit()
        
        scan_id = scan.scan_id
        
    # Start thread
    thread = threading.Thread(
        target=scan_directory_task,
        args=(app, scan_id, paths)
    )
    thread.daemon = True
    thread.start()
    
    return scan_id

def get_scan_status(scan_id):
    """Return the progress of a scan."""
    scan_id_int = int(scan_id)
    if scan_id_int in scan_progress:
        return scan_progress[scan_id_int]
    
    # Check DB if not in memory
    scan = Scans.query.get(scan_id_int)
    if scan:
        return {
            'status': scan.status,
            'files_processed': scan.total_files,
            'current_phase': 'Done' if scan.status == 'completed' else scan.status
        }
    return {'status': 'not_found'}

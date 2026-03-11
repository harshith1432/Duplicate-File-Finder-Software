import os
import shutil
from datetime import datetime
from flask import current_app
from models.database_models import db, Files

def delete_files_safely(file_ids):
    """
    Moves specified files to the safe recycle bin instead of permanent deletion.
    """
    recycle_bin = current_app.config['RECYCLE_BIN_PATH']
    
    # Create a unique timestamped folder for this deletion batch
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    batch_dir = os.path.join(recycle_bin, f"batch_{timestamp}")
    os.makedirs(batch_dir, exist_ok=True)
    
    results = {'success': [], 'failed': []}
    
    files = Files.query.filter(Files.file_id.in_(file_ids)).all()
    
    for file_record in files:
        if file_record.status != 'active':
            results['failed'].append({'id': file_record.file_id, 'reason': 'Already deleted or recycled'})
            continue
            
        original_path = file_record.file_path
        filename = os.path.basename(original_path)
        
        # Avoid naming collisions in recycle bin by appending file_id
        safe_name = f"{file_record.file_id}_{filename}"
        destination = os.path.join(batch_dir, safe_name)
        
        try:
            if os.path.exists(original_path):
                shutil.move(original_path, destination)
                file_record.status = 'recycled'
                file_record.file_path = destination # Update path to recycle bin
                db.session.commit()
                results['success'].append(file_record.file_id)
            else:
                results['failed'].append({'id': file_record.file_id, 'reason': 'File not found on disk'})
                file_record.status = 'deleted' # Physically gone
                db.session.commit()
        except Exception as e:
            db.session.rollback()
            results['failed'].append({'id': file_record.file_id, 'reason': str(e)})
            print(f"Failed to safely delete {original_path}: {e}")
            
    return results

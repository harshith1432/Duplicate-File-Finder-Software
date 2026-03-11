from sqlalchemy import func, desc
from models.database_models import db, Files, Scans
import psutil
from collections import defaultdict

def get_disk_usage(path='/'):
    """Get system disk usage statistics."""
    try:
        usage = psutil.disk_usage(path)
        return {
            'total': usage.total,
            'used': usage.used,
            'free': usage.free,
            'percent': usage.percent
        }
    except Exception as e:
        print(f"Error getting disk usage: {e}")
        return None

def analyze_storage():
    """Analyze storage based on the latest scan data in DB."""
    # Get last scan
    last_scan = Scans.query.order_by(Scans.scan_id.desc()).first()
    
    analysis = {
        'disk_usage': get_disk_usage(),
        'file_types': [],
        'largest_files': [],
        'scan_id': last_scan.scan_id if last_scan else None,
        'total_scanned_files': last_scan.total_files if last_scan else 0,
        'total_wasted_space': last_scan.space_wasted if last_scan else 0
    }
    
    if last_scan:
        # File type distribution
        types_query = db.session.query(
            Files.file_type, 
            func.count(Files.file_id).label('count'),
            func.sum(Files.file_size).label('size')
        ).filter_by(scan_id=last_scan.scan_id).group_by(Files.file_type).all()
        
        for t in types_query:
            analysis['file_types'].append({
                'type': t.file_type or 'unknown',
                'count': t.count,
                'total_size': int(t.size) if t.size else 0
            })
            
        # Top 10 largest files
        largest = Files.query.filter_by(
            scan_id=last_scan.scan_id, 
            status='active'
        ).order_by(Files.file_size.desc()).limit(10).all()
        
        for f in largest:
            analysis['largest_files'].append({
                'id': f.file_id,
                'path': f.file_path,
                'size': f.file_size,
                'type': f.file_type
            })
            
    return analysis

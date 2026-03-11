from app import app
from models.database_models import db, Scans, Files, DuplicateGroups

with app.app_context():
    last_scan = Scans.query.order_by(Scans.scan_id.desc()).first()
    if last_scan:
        print(f"Last Scan ID: {last_scan.scan_id}")
        print(f"Status: {last_scan.status}")
        print(f"Total Files: {last_scan.total_files}")
        print(f"Duplicates Found: {last_scan.duplicates_found}")
        
        groups = DuplicateGroups.query.filter_by(scan_id=last_scan.scan_id).all()
        print(f"\nDuplicate Groups: {len(groups)}")
        for g in groups:
            files = Files.query.filter_by(file_hash=g.file_hash, scan_id=last_scan.scan_id).all()
            print(f"Group {g.group_id} ({g.file_hash}):")
            for f in files:
                print(f"  - {f.file_path}")
    else:
        print("No scans found.")

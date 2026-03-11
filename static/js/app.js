// Utility function to format bytes
function formatBytes(bytes, decimals = 2) {
    if (!+bytes) return '0 B';
    const k = 1024;
    const dm = decimals < 0 ? 0 : decimals;
    const sizes = ['B', 'KB', 'MB', 'GB', 'TB', 'PB', 'EB', 'ZB', 'YB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(dm))} ${sizes[i]}`;
}

document.addEventListener('DOMContentLoaded', () => {

    // --- Scanning Logic (settings.html) ---
    const btnStartScan = document.getElementById('btn-start-scan');
    if (btnStartScan) {
        btnStartScan.addEventListener('click', () => {
            const pathsInput = document.getElementById('scan-paths').value;
            if (!pathsInput.trim()) {
                alert('Please enter at least one directory path to scan.');
                return;
            }

            const paths = pathsInput.split('\n').map(p => p.trim()).filter(p => p.length > 0);
            
            btnStartScan.disabled = true;
            btnStartScan.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Initializing...';
            
            fetch('/api/scan/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ paths: paths })
            })
            .then(res => res.json())
            .then(data => {
                if (data.scan_id) {
                    // Redirect to dashboard to monitor progress
                    window.location.href = '/';
                } else {
                    alert('Failed to start scan.');
                    btnStartScan.disabled = false;
                    btnStartScan.innerHTML = '<i class="fa-solid fa-radar"></i> Start Deep Scan';
                }
            })
            .catch(err => {
                console.error(err);
                btnStartScan.disabled = false;
                btnStartScan.innerHTML = '<i class="fa-solid fa-radar"></i> Start Deep Scan';
            });
        });
    }

    // --- Dashboard Specific Logic (index.html root) ---
    const scanWidget = document.getElementById('active-scan-widget');
    if (scanWidget) {
        // Poll for active scans loosely
        // In a complex app, we'd store the active scan_id in local storage or session
        // For simplicity, we assume we just poll the latest scan if we know it's running
        // Or we could fetch the latest scan ID from a new API endpoint.
        
        // Let's implement a rudimentary polling if we stored an ID, 
        // but for now, we'll focus on the duplicates view functionality.
    }

    // --- Duplicates View Logic (duplicates.html) ---
    const duplicatesContainer = document.getElementById('duplicates-container');
    if (duplicatesContainer) {
        const spinner = document.getElementById('loading-spinner');
        const btnAutoSelect = document.getElementById('btn-auto-select');
        const btnDeleteSelected = document.getElementById('btn-delete-selected');
        
        // Show spinner
        spinner.style.display = 'flex';
        
        fetch('/api/duplicates')
            .then(res => res.json())
            .then(data => {
                spinner.style.display = 'none';
                if (!data.groups || data.groups.length === 0) {
                    duplicatesContainer.innerHTML = '<div class="glass-panel" style="text-align: center; padding: 3rem;"><i class="fa-solid fa-check-circle" style="font-size: 3rem; color: var(--accent-success); margin-bottom: 1rem;"></i><h2>No duplicates found!</h2><p class="text-muted">Your folders are clean, or a scan hasn\'t been completed yet.</p></div>';
                    btnAutoSelect.disabled = true;
                    return;
                }
                
                const groupTemplate = document.getElementById('duplicate-group-template');
                const fileTemplate = document.getElementById('duplicate-file-template');
                
                data.groups.forEach((group, index) => {
                    const groupClone = groupTemplate.content.cloneNode(true);
                    
                    groupClone.querySelector('.group-id').textContent = index + 1;
                    groupClone.querySelector('.file-count').textContent = group.files.length;
                    
                    // Wasted size assumes 1 file is kept, others are deleted
                    const wasted = group.files[0].size * (group.files.length - 1);
                    groupClone.querySelector('.wasted-size').textContent = formatBytes(wasted);
                    
                    const filesContainer = groupClone.querySelector('.group-files');
                    
                    group.files.forEach((file, fIndex) => {
                        const fileClone = fileTemplate.content.cloneNode(true);
                        
                        fileClone.querySelector('.file-name').textContent = file.path.split(/[\/\\]/).pop();
                        fileClone.querySelector('.file-name').title = file.path;
                        fileClone.querySelector('.file-path').textContent = file.path;
                        fileClone.querySelector('.file-size-badge').textContent = formatBytes(file.size);
                        
                        const checkbox = fileClone.querySelector('.file-checkbox');
                        checkbox.dataset.fileId = file.id;
                        checkbox.dataset.groupId = group.group_id;
                        
                        // Icon based on type
                        const icon = fileClone.querySelector('.file-icon i');
                        if(['jpg','png','jpeg','gif'].includes(file.type)) {
                            icon.className = 'fa-solid fa-image';
                        } else if(['mp4','avi','mkv'].includes(file.type)) {
                            icon.className = 'fa-solid fa-video';
                        } else if(['pdf','doc','docx'].includes(file.type)) {
                            icon.className = 'fa-solid fa-file-lines';
                        }
                        
                        // Mark first file implicitly as "original" initially
                        if (fIndex === 0) {
                            fileClone.querySelector('.original-badge').style.display = 'block';
                            fileClone.querySelector('.file-row').classList.add('original-file');
                        }
                        
                        checkbox.addEventListener('change', updateDeleteButtonState);
                        
                        filesContainer.appendChild(fileClone);
                    });
                    
                    duplicatesContainer.appendChild(groupClone);
                });
            })
            .catch(err => {
                spinner.style.display = 'none';
                console.error("Error loading duplicates:", err);
            });

        function updateDeleteButtonState() {
            const checkedBoxes = document.querySelectorAll('.file-checkbox:checked');
            btnDeleteSelected.disabled = checkedBoxes.length === 0;
            if(checkedBoxes.length > 0) {
                btnDeleteSelected.innerHTML = `<i class="fa-solid fa-trash-can"></i> Recycle Selected (${checkedBoxes.length})`;
            } else {
                btnDeleteSelected.innerHTML = `<i class="fa-solid fa-trash-can"></i> Recycle Selected`;
            }
        }

        btnAutoSelect.addEventListener('click', () => {
            // Auto select all files EXCEPT the first one in each group
            document.querySelectorAll('.duplicate-group').forEach(group => {
                const checkboxes = group.querySelectorAll('.file-checkbox');
                checkboxes.forEach((cb, index) => {
                    // Select all except index 0
                    cb.checked = (index !== 0);
                });
            });
            updateDeleteButtonState();
        });

        btnDeleteSelected.addEventListener('click', () => {
            const checkedBoxes = document.querySelectorAll('.file-checkbox:checked');
            const fileIds = Array.from(checkedBoxes).map(cb => parseInt(cb.dataset.fileId));
            
            if (fileIds.length === 0) return;
            
            if (!confirm(`Are you sure you want to move ${fileIds.length} files to the recycle bin?`)) return;
            
            btnDeleteSelected.disabled = true;
            btnDeleteSelected.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Processing...';
            
            fetch('/api/delete-files', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ file_ids: fileIds })
            })
            .then(res => res.json())
            .then(data => {
                alert(data.message);
                // Reload the view
                window.location.reload();
            })
            .catch(err => {
                console.error(err);
                alert("Error deleting files.");
                window.location.reload();
            });
        });
    }

    // --- Storage Analyzer Logic (storage.html) ---
    const ctx = document.getElementById('fileTypeChart');
    if (ctx) {
        fetch('/api/storage-analysis')
            .then(res => res.json())
            .then(data => {
                // Populate Disk Usage
                if (data.disk_usage) {
                    document.getElementById('disk-percent').textContent = `${data.disk_usage.percent}%`;
                    document.getElementById('disk-bar').style.width = `${data.disk_usage.percent}%`;
                    
                    document.getElementById('disk-free').textContent = `Free: ${formatBytes(data.disk_usage.free)}`;
                    document.getElementById('disk-total').textContent = `Total: ${formatBytes(data.disk_usage.total)}`;
                }

                // Populate Chart
                if (data.file_types && data.file_types.length > 0) {
                    const labels = data.file_types.map(t => t.type.toUpperCase());
                    const sizes = data.file_types.map(t => t.total_size);
                    
                    new Chart(ctx, {
                        type: 'doughnut',
                        data: {
                            labels: labels,
                            datasets: [{
                                data: sizes,
                                backgroundColor: [
                                    '#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#64748b'
                                ],
                                borderWidth: 0,
                                hoverOffset: 4
                            }]
                        },
                        options: {
                            responsive: true,
                            maintainAspectRatio: false,
                            plugins: {
                                legend: {
                                    position: 'right',
                                    labels: { color: '#94a3b8' }
                                },
                                tooltip: {
                                    callbacks: {
                                        label: function(context) {
                                            let label = context.label || '';
                                            if (label) label += ': ';
                                            label += formatBytes(context.raw);
                                            return label;
                                        }
                                    }
                                }
                            }
                        }
                    });
                }

                // Populate Table
                if (data.largest_files) {
                    const tbody = document.querySelector('#largest-files-table tbody');
                    data.largest_files.forEach(file => {
                        const tr = document.createElement('tr');
                        
                        const nameTd = document.createElement('td');
                        nameTd.textContent = file.path.split(/[\/\\]/).pop();
                        
                        const pathTd = document.createElement('td');
                        pathTd.textContent = file.path;
                        pathTd.style.maxWidth = '300px';
                        pathTd.style.overflow = 'hidden';
                        pathTd.style.textOverflow = 'ellipsis';
                        pathTd.style.whiteSpace = 'nowrap';
                        pathTd.title = file.path;
                        
                        const typeTd = document.createElement('td');
                        typeTd.textContent = file.type ? file.type.toUpperCase() : 'UNKNOWN';
                        
                        const sizeTd = document.createElement('td');
                        sizeTd.textContent = formatBytes(file.size);
                        
                        tr.appendChild(nameTd);
                        tr.appendChild(pathTd);
                        tr.appendChild(typeTd);
                        tr.appendChild(sizeTd);
                        tbody.appendChild(tr);
                    });
                }
            })
            .catch(err => console.error(err));
    }
});

# 🚀 Smart Duplicate File Manager

[![CI](https://github.com/harshith1432/Duplicate-File-Finder-Software/actions/workflows/ci.yml/badge.svg)](https://github.com/harshith1432/Duplicate-File-Finder-Software/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.12-blue.svg)

A premium, desktop-style web application built with **Flask (Python)** and **PostgreSQL** to intelligently detect, manage, and safely remove duplicate files from your computer. Featuring a modern glassmorphism design and deep-scan algorithms.

---

## ✨ Key Features

- **🔍 Multi-Level Duplicate Detection**:
  - Size & Extension matching (Speed-optimized).
  - SHA-256 deep hashing (100% Accuracy).
  - Perceptual Image Hashing (Finds similar images).
- **📊 Storage Analysis**: Dynamic charts and insights into disk usage and file distribution.
- **🛡️ Safe Recycling**: Files aren't deleted permanently; they are moved to a local `.recycle_bin` for safety.
- **✨ Premium UI**: Modern glassmorphism design with responsive widgets and real-time scan progress.
- **⚡ Proactive Scanning**: Background threading ensures your browsing experience remains fluid.

---

## 📸 Screenshots

### 🖥️ Dashboard Overview
Monitor your storage health and scan status at a glance.
![Dashboard](docs/screenshots/dashboard.png)

### 📋 Intelligent Duplicate Management
Grouped duplicate identification with auto-selection and safe recycling.
![Duplicates](docs/screenshots/duplicates.png)

### 📈 Storage Analyzer
Visual breakdown of disk usage and file categories.
![Storage Analyzer](docs/screenshots/storage.png)

---

## 🛠️ Tech Stack

- **Backend**: Python 3.x, Flask, SQLAlchemy
- **Database**: PostgreSQL
- **Frontend**: Vanilla HTML5, CSS3, JavaScript (ES6+), Chart.js
- **Libraries**: Pillow, ImageHash, Psycopg2

---

## ⚙️ Installation & Setup

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/your-username/smart-duplicate-file-manager.git
   cd smart-duplicate-file-manager
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Create a `.env` file in the root directory:
   ```env
   DATABASE_URL=your_postgresql_url
   SECRET_KEY=your_secret_key
   ```

4. **Run the Application**:
   ```bash
   python app.py
   ```
   Access the app at: `http://localhost:5001/`

---

## 📜 Usage Instructions

1. **Start a Scan**: Go to the "Scan Files" tab, enter the paths you want to analyze, and click "Start Deep Scan".
2. **Review Duplicates**: Once finished, navigate to the "Duplicates" tab to see grouped copies.
3. **Clean Up**: Use "Auto-Select" to flag old copies and click "Recycle Selected" to safely move them to the recycle bin.
4. **Analyze**: Check the "Storage Analyzer" for a visual report of your storage usage.

---
*Created as part of the 100 Days of Code Program.*

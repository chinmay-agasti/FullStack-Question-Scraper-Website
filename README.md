# Question Scraper & Management Web Application

A complete, production-ready full-stack website built with **Django**, **SQLite**, and **Tailwind CSS**. Users can browse, search, and bookmark practice questions across 22 technical domains. Admins can run background scrapers, import question sheets (CSV/Excel), and perform CRUD operations on questions and domains.

---

## 🌟 Features

* **Interactive Home Page**: Dynamic statistics dashboard, domain categories grid, and a list of recently added questions.
* **Filterable Domain Pages**: Custom paginated lists in table format, sorting by fields (newest, oldest, views, difficulty), and instant tag filters.
* **Instant Search System**: Navbar and hero search bars with AJAX suggestions that update as you type.
* **Markdown Code Solutions**: Detailed question detail view incorporating **Marked.js** for markdown parsing and **Prism.js** for code syntax highlighting.
* **Dynamic Bookmark System**: Log in to bookmark questions, remove bookmarks, and review saved questions on your personal profile dashboard.
* **Custom Admin Control Center**: 
  * Real-time scraping console displaying execution logs and progress bars via AJAX.
  * Bulk importer supporting CSV and XLSX files (checks headers and filters duplicates).
  * CRUD interfaces for adding, editing, and deleting questions or categories.
* **Modular Web Scraper**: Rate-limited, robots.txt-compliant, scraping pipelines with fallback offline datasets in case of rate limits or connectivity loss.

---

## 🏗️ Folder Structure

The project has been restructured to separate backend Django code from frontend templates and assets:

```
Question Scraper/
├── backend/                      # Django backend server & configuration
│   ├── manage.py                 # Django management script
│   ├── db.sqlite3                # SQLite database containing 22 categories
│   ├── requirements.txt          # Python package requirements
│   ├── core/                     # Configuration and core logic views
│   ├── accounts/                 # User profiles, auth, and bookmarks
│   ├── questions/                # Domain views and search JSON APIs
│   ├── scraper/                  # Background worker manager & custom dashboard
│   └── scrapers/                 # Scraper engines (Python, ML, DSA, etc.)
│
└── frontend/                     # UI components, templates, and styling assets
    ├── templates/                # Global and application-specific HTML views
    ├── static/                   # CSS, scripts, and media resources
    └── media/                    # Dynamic media / download uploads
```


---

## 🚀 Setup & Execution Guide

### 1. Prerequisites
Ensure Python (v3.8+) is installed. Since you are using Anaconda, you can use the Anaconda prompt.

### 2. Move to Backend Directory
Open your terminal and navigate to the backend directory:
```bash
cd "c:\Users\swati\Question Scraper\backend"
```

### 3. Verify Dependencies
Install any missing libraries listed in `requirements.txt`:
```bash
C:\Users\swati\anaconda3\python.exe -m pip install -r requirements.txt
```

### 4. Seed the Database
Seed the 22 categories and sample questions:
```bash
C:\Users\swati\anaconda3\python.exe manage.py seed_data
```

### 5. Launch the Server
Start Django's local development server:
```bash
C:\Users\swati\anaconda3\python.exe manage.py runserver
```

Open your browser and navigate to **`http://127.0.0.1:8000/`**.

---

## 🔒 Administrative Access

Log in with the pre-seeded admin credentials:
* **Username**: `admin`
* **Password**: `admin123`

You can access the custom admin console directly at: **`http://127.0.0.1:8000/scraper/admin-dashboard/`** or by clicking the **Admin Panel** button in the navigation bar when logged in as an administrator.

---

## 🔧 Scraper & Importer Architecture

### Scraper System
Scraping is triggered via an AJAX POST request from the Admin Control Panel. 
1. **Runner Module**: Spins up a daemon Python background thread for the request, ensuring the main application remains responsive.
2. **Rate Limiting & Robots.txt**: The base scraper parses the target site's `robots.txt` and throttles requests (1-second delays) to prevent server overload.
3. **Data Cleaning**: Parses Wikipedia sections using **BeautifulSoup4**, strips citation symbols, cleans HTML tags, and inserts records into SQLite using Django ORM.
4. **Offline Fallback**: If requests fail or the network is offline, the scraper loads a high-quality preloaded domain dataset to guarantee the task succeeds.

### Excel / CSV Importer
Admins can upload spreadsheets under the `/scraper/import/` route. The system parses files using `pandas`, checks for the required columns (`question` and `domain`), sanitizes cell inputs, discards duplicates, and displays a row-by-row log of successes or parsing errors.
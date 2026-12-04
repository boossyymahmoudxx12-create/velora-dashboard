# VELORA COSMETICS Backend
Fictional data, USD, Jan–Dec 2026.
## Local Windows setup
Extract ZIP, open CMD in the folder, run `py -m pip install -r requirements.txt` (or install Flask alone with `py -m pip install Flask`), then `py app.py`. Open http://127.0.0.1:5000/ . Database is included; `py create_database.py` resets it to the reproducible sample data.
## API
GET /api/dashboard ; optional branch_id (1–5), category_id (1–4). Omit parameters for All. Example /api/dashboard?branch_id=2&category_id=1 . Same-origin frontend: fetch('/api/dashboard'). Replace templates/index.html with team HTML and place CSS/JS in static/ using Flask static URLs.
## Deployment (Render example, not deployed)
Upload project to a Git repository, including velora.db. Create a Python Web Service on Render and connect repository. Build command: pip install -r requirements.txt . Start command: gunicorn --bind 0.0.0.0:$PORT app:app . Open the assigned HTTPS URL and /api/dashboard. SQLite is read-only in this app; bundled sample database works without persistent disk. For future writes use persistent storage. Hosting account and deployment are required separately.
## Database design
branches 1:N sales, branches 1:N expenses, categories 1:N products, products 1:N sales. Each table has its own ID primary key; child IDs are foreign keys. Sales: 960 records (5*16*12); expenses: 240 records (5*12*4). Each category receives operating expenses proportional to its annual revenue within each branch. COGS is directly attributable. All figures rounded to cents only at output; small rounding differences are possible.
## Report text
The backend uses a relational SQLite database to store fictional sales and operating expenses. Flask exposes a JSON endpoint that aggregates revenue, cost of goods sold, expenses, profit and units sold using SQL. Optional branch and category filters are applied using parameterized queries. Operating expenses are aggregated independently of sales to prevent double counting and allocated to categories according to their revenue share within each branch. Monthly revenue is ordered chronologically, and products are ranked by units sold. The database includes primary and foreign keys to maintain referential integrity.
## Screenshots
Open velora.db in DB Browser for SQLite, select Browse Data, and capture each of the five tables. Capture the API response and the deployed URL after deployment. The temporary HTML is not the final dashboard.

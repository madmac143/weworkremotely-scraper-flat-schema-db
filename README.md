# Job Scraper

A Python project that scrapes remote job listings and stores them in a SQLite database.  
This repository includes the scraper code, database schema, and a sample output database so you can explore results immediately.

---

## Features
- Scrapes job postings with fields:
  - **title**
  - **company**
  - **location**
  - **url** (unique per job)
  - **source** (e.g. We Work Remotely)
  - **category** (e.g. Full‑Stack Programming, Design)
  - **scraped_at** (timestamp of insertion)
- Stores results in a SQLite database (`jobs.db`).
- Prevents duplicates with a unique URL constraint.
- A **simple flat schema** (easy to inspect in DB Browser).

---

## Project Structure

job-scraper/ │ ├── scraper.py          # scraping logic ├── db_utils.py         # database schema + insert functions ├── jobs.db             # sample database with scraped jobs ├── requirements.txt    # dependencies └── README.md           # this file


---

## Setup & Usage

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/job-scraper.git
   cd job-scraper



2. Install dependencies:

pip install -r requirements.txt



3. Initialize the database:

python -c "import db_utils; db_utils.init_db()"



4. Run the scraper:

python scraper.py



5. Open the database in DB Browser for SQLite to explore results:

Open jobs.db


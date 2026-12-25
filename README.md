# Nemo

Nemo is a campus lost-and-found web application. Users can report lost or found items, browse and search recent reports, and send messages about an item. A reporter can use a secret code to view messages and mark an item as returned.

## Key Features

- Report an item as lost or found, with its category, location, date, description, and contact details.
- Browse recent, unreturned reports and filter by item type or category.
- Search reports by words in the item title, description, or location.
- View possible matches between lost and found reports in the same category.
- Send a message about a report without displaying the reporter’s contact details publicly.
- Use a secret code to view messages about your report and mark the item as returned.
- Use the PIN-protected admin page to view and delete reports and download a CSV export.
- Access a JSON endpoint at `/api/items` for public item details.

Matching uses shared words in the title and description, plus a same-location point. Results require a minimum match score and are limited to three possible matches.

## Technologies Used

- **Python** for application logic.
- **Flask** for HTTP routes and request handling.
- **Jinja** templates, included with Flask, for server-rendered HTML pages.
- **SQLite** for storing reports and messages.
- **HTML and CSS** for the web interface.
- **python-dotenv** for loading settings from a `.env` file.
- **Docker and Docker Compose** for building and running the containerized app.

## Installation and Setup

### Option 1: Run with Docker Compose

Install Docker Desktop or Docker Engine with the Compose plugin. From the project folder, run:

```bash
docker compose up --pull always --build
```

Compose builds the image, starts the app, and initializes the SQLite database when the database file is missing. Open [http://localhost:5050](http://localhost:5050).

The database is stored in a Docker volume named `nemo-data`, so it persists when the container is stopped. Stop the app with `Ctrl+C`. To stop and remove the Compose service and network, run:

```bash
docker compose down
```

The named database volume is retained by that command.

### Option 2: Run with Python

Use Python and `pip` in a terminal from the project folder.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install the project dependencies:

```bash
pip install -r requirements.txt
```

Create a local `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

On macOS or Linux:

```bash
cp .env.example .env
```

Edit `.env` and set a private `SECRET_KEY` and `ADMIN_PIN`. Initialize the database:

```bash
python setup_db.py
```

To initialize the database and load the sample records instead, run:

```bash
python setup_db.py --sample
```

The sample-data command prints the secret code for the last inserted sample item. Keep that code if you want to open its messages or mark that item as returned.

## How to Run the Project

After completing the Python setup and database initialization, run:

```bash
python run.py
```

Open [http://localhost:5050](http://localhost:5050). The app uses the `PORT` setting if it is configured.

To run the automated tests after installing the requirements, use:

```bash
python -m unittest discover -s tests -v
```

## Application Settings

The application reads these environment variables:

| Setting | Purpose | Default or example |
| --- | --- | --- |
| `SECRET_KEY` | Flask session signing key. Required by `run.py`. | Example value in `.env.example`: `change-this-to-a-long-random-text` |
| `ADMIN_PIN` | PIN used to sign in to the admin page. Required by `run.py`. | Example value in `.env.example`: `change-this-pin` |
| `PORT` | Port used by the Flask development server. | `5050` |
| `HIDE_AFTER_DAYS` | Number of days after which reports are hidden from the public listing. | `30` |
| `DATABASE` | SQLite database file path. | Defaults to `nemo.db` in the project folder; Compose sets `/data/nemo.db`. |

For Docker Compose, values can be set in the shell or in a project `.env` file. Compose reads `.env` for variable substitution; `.env.example` is a reference file and is not loaded automatically. The Compose configuration supplies local fallback values for `SECRET_KEY` and `ADMIN_PIN`. Set your own values before using the app beyond local testing.

Do not commit real secrets or place them in a container image.

## Project Structure

```text
.
├── app/
│   ├── __init__.py          # Flask app configuration and route registration
│   ├── admin.py             # Admin login, report management, and CSV export
│   ├── db.py                # SQLite connection and database helper functions
│   ├── items.py             # Public item pages, reporting, claims, and JSON endpoint
│   ├── matcher.py           # Possible-match scoring
│   ├── schema.sql           # SQLite tables for items and claims
│   ├── static/
│   │   └── style.css        # Application styles
│   └── templates/           # Jinja HTML templates
├── data/
│   └── sample_items.csv     # Sample records loaded by setup_db.py --sample
├── tests/
│   └── test_app.py          # Automated application tests
├── .dockerignore            # Files excluded from Docker build context
├── .env.example             # Example application settings
├── .gitignore               # Locally ignored files
├── docker-compose.yml       # Local Compose service and persistent database volume
├── Dockerfile               # Container image definition
├── requirements.txt         # Python package dependencies
├── run.py                   # Checks required settings and starts Flask
└── setup_db.py              # Creates or resets the database; can load sample data
```

## Screenshots


- `docs/images/home.png` — home page with search and filters.
- `docs/images/report-form.png` — lost-or-found report form.
- `docs/images/item-details.png` — item details and possible matches.
- `docs/images/admin.png` — admin page showing report management.

Example Markdown for adding a screenshot after saving it:

```markdown
![Nemo home page](docs/images/home.png)
```

## Usage Instructions

1. Open the home page to browse reports, search by text, or filter by item type and category.
2. Choose **I lost something** or **I found something** to submit a report.
3. Save the secret code shown after submitting. The app displays it once.
4. Open an item and use the message form to contact the person who reported it.
5. To read messages about your own report, enter its secret code on the item page.
6. From the messages page, use the same code-protected flow to mark the item as returned.
7. Open **Admin** in the page footer and sign in with `ADMIN_PIN` to review reports, delete a report, or download the CSV export.

The admin CSV export contains contact details. Keep exported files private.

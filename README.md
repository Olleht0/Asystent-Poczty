# Asystent-Poczty

## Run with Docker Compose

Start the API and Streamlit dashboard:

```sh
docker compose up --build
```

Open the dashboard at <http://localhost:8501> or the API at <http://localhost:8000>.
The SQLite database is stored in the `email_data` Docker volume and survives container
recreation. Compose uses `/data/email_assistant_v2.db` so an older database in the
volume is left untouched; existing records are not copied automatically.

On startup, the API creates the SQLite tables for users, emails, states, tasks,
analysis, categories, and priorities if they do not already exist. Categories and
priorities are stored in lookup tables and referenced by their IDs.
The categories are `all`, `social`, `work`, `spam`, and `trash`; priorities are
`not-important`, `less-important`, `important`, `more-important`, and
`very-important`. Analysis records can store generated text summaries in the
`summary` column.

The API provides `POST /auth/register` and `POST /auth/login`. Both return a
bearer token that expires after 12 hours; `POST /auth/logout` revokes the active
token. Email routes require a valid bearer token. Passwords must contain at
least 8 characters and are stored as salted PBKDF2 hashes.
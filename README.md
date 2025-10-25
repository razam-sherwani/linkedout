# LinkedOut


## Getting Started

1. Install `uv`, a modern pip alternative -- https://docs.astral.sh/uv/getting-started/installation/
2. Clone the repo
3. Run `uv sync` to install the dependencies (alternative to `pip install requirements.txt`)
4. [Activate the virtual environment](https://docs.astral.sh/uv/pip/environments/) every time you begin to develop


## Important Notes

- always activate the virtual environment before running comments
- Don't use `pip install <library>`, instead use `uv add`



## Deployment steps

1. Clone the repo (or pull) via the mirror
2. Run `uv sync`
3. run `python manage.py collectstatic` (for import/export)
4. Rename `.env.example` to `.env` and supply email creds (see below section)
5. delete `db.sqlite3`
5. run `python manage.py migrate`
6. run `python manage.py populate_seekers`
7. run `python manage.py populate_jobs`

## Email Creds


- Go to: [https://myaccount.google.com/apppasswords]
- Log in to your Google account.
- Under “Select app,” choose Mail.
- Under “Select device,” choose Other (Custom name) → type LinkedOut.
- Click Generate.
- Copy the 16-character password that appears — it should look like this: abcd efgh ijkl mnop
- Paste it into your .env (NOT .env.example!): EMAIL_HOST_PASSWORD = 'abcd efgh ijkl mnop'




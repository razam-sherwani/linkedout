# LinkedOut


## Getting Started

1. Install `uv`, a modern pip alternative -- https://docs.astral.sh/uv/getting-started/installation/
2. Clone the repo
3. Run `uv sync` to install the dependencies (alternative to `pip install requirements.txt`)
4. [Activate the virtual environment](https://docs.astral.sh/uv/pip/environments/) every time you begin to develop


## Important Notes

- always activate the virtual environment before running comments
- Don't use `pip install <library>`, instead use `uv add`



## Deployment notes

- need to run `python manage.py collectstatic` (for import/export)
- need to rename `.env.example` to `.env` and supply email creds



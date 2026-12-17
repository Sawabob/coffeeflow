"""Initialize the configured SQLite database and run the production WSGI server."""
import os
import subprocess
import sys
from pathlib import Path


def main():
    database = os.environ.get('COFFEEFLOW_DATABASE')
    if database:
        Path(database).parent.mkdir(parents=True, exist_ok=True)
    flask_cli = [sys.executable, '-m', 'flask', '--app', 'coffeeflow']
    subprocess.run([*flask_cli, 'init-db'], check=True)
    if os.environ.get('COFFEEFLOW_DEMO') == '1':
        subprocess.run([*flask_cli, 'seed-demo', '--if-empty'], check=True)
    port = os.environ.get('PORT', '8080')
    os.execvp('waitress-serve', ['waitress-serve', f'--listen=0.0.0.0:{port}', 'wsgi:app'])


if __name__ == '__main__':
    main()

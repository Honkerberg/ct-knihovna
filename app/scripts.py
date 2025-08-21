import subprocess


def migrate():
    """Run database migrations"""
    subprocess.run(["alembic", "upgrade", "head"], check=True)


def start():
    """Start the development server"""
    subprocess.run([
        "uvicorn", "app.main:app",
        "--reload", "--host", "0.0.0.0", "--port", "8000"
    ], check=True)


def test():
    """Run tests"""
    subprocess.run(["pytest"], check=True)

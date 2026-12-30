import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import dotenv

BACKEND_DIR = Path(__file__).resolve().parent
DATABASE_URL = os.environ.get(
    "E2E_DATABASE_URL", "postgresql://test@localhost:5433/filequery_e2e_test"
)
PORT = int(os.environ.get("E2E_PORT", "8000"))
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:3000")
PUBLIC_URL = os.environ.get("E2E_PUBLIC_URL", f"http://localhost:{PORT}")

parsed = urlparse(DATABASE_URL)
if parsed.hostname not in {"localhost", "127.0.0.1"} or not parsed.path.endswith(
    "_test"
):
    sys.exit("E2E_DATABASE_URL must point at localhost and a database ending in _test")

# Never pick up backend/.env (it points at real cloud services): run from an empty directory
# and stop python-dotenv from loading it either.
os.chdir(tempfile.mkdtemp(prefix="filequery-e2e-"))
sys.path.insert(0, str(BACKEND_DIR))


dotenv.load_dotenv = lambda *args, **kwargs: False

os.environ.update(
    {
        "DATABASE_URL": DATABASE_URL,
        "AWS_REGION": "eu-north-1",
        "AWS_BUCKET_NAME": "e2e-bucket",
        "AWS_ACCESS_KEY_ID": "",
        "AWS_SECRET_ACCESS_KEY": "",
        "SQS_QUEUE_URL": "https://sqs.invalid/queue",
        "BEDROCK_CHAT_MODEL_ID": "e2e-model",
        "SECRET_KEY": "e2e-secret-key-e2e-secret-key-e2e-secret-key",
        "ALGORITHM": "HS256",
        "REDIS_URI": "memory://",
        "ENVIRONMENT": "test",
        "FRONTEND_URL": FRONTEND_URL,
        "POSTHOG_API_KEY": "",
        "POSTHOG_ID_SALT": "",
        "INTERNAL_API_SECRET": os.environ.get(
            "INTERNAL_API_SECRET", "e2e-internal-secret"
        ),
    }
)


def recreate_database():
    import psycopg2
    from psycopg2 import sql

    name = parsed.path.lstrip("/")
    admin = psycopg2.connect(
        host=parsed.hostname, port=parsed.port, user=parsed.username, dbname="postgres"
    )
    admin.autocommit = True
    with admin.cursor() as cursor:
        cursor.execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(
                sql.Identifier(name)
            )
        )
        cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    admin.close()


recreate_database()

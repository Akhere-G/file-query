"""Backend for the Playwright end-to-end tests.

Runs the real FastAPI app, database schema and ingestion pipeline, but against a throwaway
Postgres database and with S3, SQS and Bedrock replaced by the in-memory fakes from
tests/fakes.py. Nothing here can reach AWS or the production database.

    ../.venv-or-venv/bin/python e2e_server.py

Environment: E2E_DATABASE_URL (default postgresql://test@localhost:5433/filequery_e2e_test),
E2E_PORT (default 8000), FRONTEND_URL (default http://localhost:3000).
"""

import os
import time
from typing import Annotated

from e2e_environment import DATABASE_URL, PORT, PUBLIC_URL
from fastapi import File, Form, HTTPException, UploadFile
from sqlalchemy import text

from src import aws
from src.database import Base, engine
from src.features.demo import demo_service
from src.main import app, register_models
from src.settings import settings
from tests.fakes import Fakes, FakeS3

assert settings.REDIS_URI == "memory://" and settings.DATABASE_URL == DATABASE_URL

register_models()
with engine.begin() as connection:
    connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
Base.metadata.create_all(engine)


class BrowserReachableS3(FakeS3):
    """Presigned POSTs point at this server, which enforces the same conditions S3 would."""

    def __init__(self):
        super().__init__()
        self.conditions = {}

    def generate_presigned_post(self, Bucket, Key, **kwargs):
        self.conditions[Key] = kwargs.get("Conditions", [])
        return {
            "url": f"{PUBLIC_URL}/__fake_s3/upload",
            "fields": {"key": Key, **kwargs.get("Fields", {})},
        }


fakes = Fakes().use_semantic()
fakes.s3 = BrowserReachableS3()

# Real embedding takes a moment; without a delay a file would be "processed" before the UI
# ever shows the processing state, which is the behaviour the end-to-end tests want to see.
EMBED_DELAY_SECONDS = float(os.environ.get("E2E_EMBED_DELAY_SECONDS", "1.5"))
_embed = fakes.bedrock.invoke_model


def slow_embed(**kwargs):
    time.sleep(EMBED_DELAY_SECONDS)
    return _embed(**kwargs)


fakes.bedrock.invoke_model = slow_embed
aws.s3_client = lambda: fakes.s3
aws.sqs_client = lambda: fakes.sqs
aws.bedrock_runtime_client = lambda: fakes.bedrock
aws.bedrock_agent_client = lambda: fakes.agent


class InMemoryRedis:
    def __init__(self):
        self.counts = {}

    def incr(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1
        return self.counts[key]

    def expire(self, key, seconds):
        pass


_redis = InMemoryRedis()
demo_service.get_redis = lambda: _redis


@app.post("/__fake_s3/upload", status_code=204)
async def fake_s3_upload(
    key: Annotated[str, Form()], file: Annotated[UploadFile, File()]
):
    data = await file.read()
    for condition in fakes.s3.conditions.get(key, []):
        is_size_rule = (
            isinstance(condition, list) and condition[0] == "content-length-range"
        )
        if is_size_rule and not condition[1] <= len(data) <= condition[2]:
            raise HTTPException(
                status_code=403, detail="EntityTooLarge or EntityTooSmall"
            )
    fakes.s3.put(key, data)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")

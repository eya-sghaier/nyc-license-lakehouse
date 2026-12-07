import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=False)


def get_storage_options() -> dict[str, str]:
    """Return the S3 storage options required by Delta Lake."""

    required_variables = [
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
        "AWS_REGION",
        "AWS_ENDPOINT_URL",
        "S3_BUCKET",
    ]

    missing = [
        name for name in required_variables
        if not os.getenv(name)
    ]

    if missing:
        raise ValueError(
            f"Missing environment variables: {', '.join(missing)}"
        )

    allow_http_value = os.getenv("S3_ALLOW_HTTP", "false").lower()

    if allow_http_value not in {"true", "false"}:
        raise ValueError("S3_ALLOW_HTTP must be 'true' or 'false'.")

    return {
        "AWS_ACCESS_KEY_ID": os.environ["AWS_ACCESS_KEY_ID"],
        "AWS_SECRET_ACCESS_KEY": os.environ["AWS_SECRET_ACCESS_KEY"],
        "AWS_REGION": os.environ["AWS_REGION"],
        "AWS_ENDPOINT_URL": os.environ["AWS_ENDPOINT_URL"],
        "allow_http": allow_http_value,
        "virtual_hosted_style_request": "false",
    }


def get_s3_uri(path: str) -> str:
    """Build an S3 URI inside the configured project bucket."""

    bucket = os.getenv("S3_BUCKET")

    if not bucket:
        raise ValueError("S3_BUCKET is not configured.")

    clean_path = path.strip("/")

    if not clean_path:
        raise ValueError("S3 path cannot be empty.")

    return f"s3://{bucket}/{clean_path}"
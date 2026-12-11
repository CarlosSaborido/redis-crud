import os
from dotenv import load_dotenv
import redis

load_dotenv()

RANKING_KEY = "ranking:scores"
META_KEY = "ranking:meta"
CHANNEL_NAME = "ranking:updates"


def get_client() -> redis.Redis:
    host = os.getenv("REDIS_HOST", "").strip()
    port = int(os.getenv("REDIS_PORT", "6379").strip())
    username = os.getenv("REDIS_USERNAME", "default").strip()
    password = os.getenv("REDIS_PASSWORD", "").strip()
    use_ssl = os.getenv("REDIS_SSL", "false").strip().lower() in ("1", "true", "yes")

    return redis.Redis(
        host=host,
        port=port,
        username=username or None,
        password=password or None,
        ssl=use_ssl,
        decode_responses=True,
    )


def display_name(tag: str) -> str:
    """Devuelve solo la parte visible antes de '#' respetando mayúsculas."""
    return tag.split("#", 1)[0].strip()
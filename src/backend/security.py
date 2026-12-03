import os

from fastapi import HTTPException, status


def check_api_key(api_key: str | None):
    expected = os.getenv("API_KEY")
    if not expected or api_key != expected:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing or wrong API key")
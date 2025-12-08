"""Entrypoint for running the AIOS HTTP webhook server."""

import os

import uvicorn


def main():
    host = os.getenv("AIOS_HTTP_HOST", "0.0.0.0")
    port = int(os.getenv("AIOS_HTTP_PORT", "8000"))
    reload = os.getenv("AIOS_UVICORN_RELOAD", "false").lower() in {"1", "true", "yes"}
    uvicorn.run("aios_service.http_api:app", host=host, port=port, reload=reload)


if __name__ == "__main__":
    main()

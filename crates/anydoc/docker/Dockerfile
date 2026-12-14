FROM python:3.12.16-slim
RUN python -m pip install --no-cache-dir --only-binary=:all: \
    "firecrawl-anydoc==0.2.5" "anyio" "fastapi" "uvicorn"
USER 1000:1000
COPY api.py /
ENTRYPOINT ["python", "/api.py"]
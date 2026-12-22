FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    ARENA_REF=mcp-docker-shipguild-arena

RUN pip install --no-cache-dir shipguild-arena==0.1.8

ENTRYPOINT ["shipguild-arena-mcp"]

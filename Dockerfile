FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
COPY config ./config
COPY sql ./sql
RUN pip install --no-cache-dir .

USER 65532:65532
ENTRYPOINT ["bizqa"]
CMD ["--help"]


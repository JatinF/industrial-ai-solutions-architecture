FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY services services
COPY agents agents
COPY rag rag
COPY fixtures fixtures
COPY docs docs
RUN pip install --no-cache-dir .
ENV INDUSTRIAL_REF_ROOT=/app
EXPOSE 8000
CMD ["industrial-ref", "serve", "--host", "0.0.0.0", "--port", "8000"]

FROM python:3.12-slim

WORKDIR /app
COPY run_job.py /app/run_job.py

# Read-only root at runtime; only /workspace is writable via mount.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

ENTRYPOINT ["python3", "/app/run_job.py"]
CMD ["--workspace", "/workspace", "--policy", "/policy"]

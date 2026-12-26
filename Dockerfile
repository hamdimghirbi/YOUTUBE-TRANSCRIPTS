FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt mcp/requirements_mcp.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements_mcp.txt

COPY . .

# FastAPI on 8000, MCP on 8001
EXPOSE 8000 8001

# Default: run only the FastAPI server
# Override CMD in docker-compose to run MCP or both
CMD ["uvicorn", "servers.api.v1.main:app", "--host", "0.0.0.0", "--port", "8000"]

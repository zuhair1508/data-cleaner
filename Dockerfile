FROM python:3.11-slim

# Install uv
RUN pip install --no-cache-dir uv

# Set working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml .
COPY uv.lock .

# Sync dependencies into project venv
# This creates .venv/ automatically
RUN uv sync --frozen

# Add virtualenv to PATH
ENV PATH="/app/.venv/bin:$PATH"

# Copy rest of the application
COPY . .

# Default command (adjust if your entry is different)
CMD ["python", "src/cli.py -input '.\data\Sales Forecast.csv' --output .\data\clean.csv --rules .\config\rules.yaml --metrics-port 8000"]

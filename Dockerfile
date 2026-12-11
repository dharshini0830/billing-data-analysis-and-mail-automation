
FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Python output settings
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Copy dependency file
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create log and chart folders
RUN mkdir -p /app/log /app/visualizations/generated_charts

# Expose Streamlit port
EXPOSE 8501

# Default command
CMD ["python", "analysis.py"]

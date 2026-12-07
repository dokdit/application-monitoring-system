
# Use Python as the base image
FROM python:3.12-slim

# Set working directory inside container
WORKDIR /app

# Copy dependencies
COPY app/requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY app/ .

# Expose Flask port
EXPOSE 5000

# Start application
CMD ["python", "app.py"]

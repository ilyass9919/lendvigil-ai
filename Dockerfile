# Base Image: Official lightweight Python
FROM python:3.11-slim

# Environment Variables to optimize Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set Working Directory
WORKDIR /app

# Install Dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
#RUN pip install gunicorn

# Copy the Application Code
COPY . .

# Set Python Path
ENV PYTHONPATH=/app

# Expose the Port
EXPOSE 5000

#CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "backend.app:app"]
CMD ["sh", "-c", "gunicorn -w 4 -b 0.0.0.0:${PORT:-5000} backend.app:app"]
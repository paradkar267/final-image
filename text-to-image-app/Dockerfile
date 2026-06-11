# Stage 1: Build the React Frontend
FROM node:18-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: Setup the Python Backend
FROM pytorch/pytorch:2.1.0-cuda12.1-cudnn8-runtime
WORKDIR /app/backend

# Install system dependencies if required (e.g., for OpenCV or other libs)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY backend/ ./

# Copy built React frontend to a 'public' folder inside backend
COPY --from=frontend-builder /app/frontend/dist ./public

# Expose the default Hugging Face Spaces / RunPod port
EXPOSE 7860
ENV PORT=7860

# Run the FastAPI server
CMD ["python", "app.py"]

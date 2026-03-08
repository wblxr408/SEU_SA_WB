#!/bin/bash
# Start FastAPI server

echo "Starting FastAPI server..."
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

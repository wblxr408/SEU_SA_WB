#!/bin/bash
# Run all tests

echo "Running tests..."
pytest tests/ -v --cov=src --cov-report=html --cov-report=term

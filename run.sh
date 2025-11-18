#!/bin/bash

# Run the Python chatbot application

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the application using uvicorn
python3 -m uvicorn main:app --host 0.0.0.0 --port 8020 --reload


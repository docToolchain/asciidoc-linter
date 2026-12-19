#!/bin/bash
# setup_test_environment.sh - Setup script for test environment

echo "Setting up test environment..."

# Upgrade pip
python -m pip install --upgrade pip

# Install project with test dependencies and the pinned lint tools
pip install -e ".[test,lint]"

echo "Test environment setup complete. You can now run: python run_tests_html.py OR python -m pytest"

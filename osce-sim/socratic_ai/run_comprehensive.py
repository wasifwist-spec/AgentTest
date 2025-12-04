import sys
import os

# Set UTF-8 encoding for stdout/stderr
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Change to the script directory
os.chdir(os.path.dirname(__file__))

# Import and launch comprehensive app
import app_comprehensive

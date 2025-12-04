import sys
import os

# Set UTF-8 encoding for stdout/stderr
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Change to the script directory
os.chdir(os.path.dirname(__file__))

# Import analytics app module and launch
import app_analytics
if hasattr(app_analytics, 'demo'):
    print("🌟 Launching Analytics Interface...")
    app_analytics.demo.launch(server_name="0.0.0.0", server_port=7863, share=False)

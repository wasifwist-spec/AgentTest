import sys
import os

# Set UTF-8 encoding for stdout/stderr
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Change to the script directory
os.chdir(os.path.dirname(__file__))

# Import enhanced app module and launch
import app_enhanced
if hasattr(app_enhanced, 'demo'):
    print("🌟 Launching Enhanced Interface...")
    app_enhanced.demo.launch(server_name="0.0.0.0", server_port=7862, share=False)

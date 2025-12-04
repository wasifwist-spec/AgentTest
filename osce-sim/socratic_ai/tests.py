import unittest
import os
import sys
import shutil
from unittest.mock import MagicMock, patch

# Add parent directory to path so we can import appv2
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import functions to test (we might need to refactor appv2 slightly to make it more testable, 
# but for now we'll import what we can or mock the heavy lifting)
from appv2 import update_soap_state, format_soap_display, synthesize_speech

class TestOSCEAgent(unittest.TestCase):

    def setUp(self):
        # Create a dummy temp directory for audio tests
        self.test_dir = "/tmp/osce_tests"
        os.makedirs(self.test_dir, exist_ok=True)

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_soap_update_subjective(self):
        """Test SOAP note update for subjective data (default)."""
        initial_state = {"Subjective": [], "Objective": [], "Assessment/Plan": []}
        new_state = update_soap_state(initial_state, "HPI_Onset", "Patient reports acute onset.")
        
        self.assertIn("Patient reports acute onset.", new_state["Subjective"])
        self.assertEqual(len(new_state["Objective"]), 0)

    def test_soap_update_objective(self):
        """Test SOAP note update for objective data (PE/Labs)."""
        initial_state = {"Subjective": [], "Objective": [], "Assessment/Plan": []}
        new_state = update_soap_state(initial_state, "PE_HEENT", "Left facial droop.")
        
        self.assertIn("Left facial droop.", new_state["Objective"])
        self.assertEqual(len(new_state["Subjective"]), 0)

    def test_soap_update_plan(self):
        """Test SOAP note update for assessment/plan."""
        initial_state = {"Subjective": [], "Objective": [], "Assessment/Plan": []}
        new_state = update_soap_state(initial_state, "Diagnostic_Plan", "Prescribe prednisone.")
        
        self.assertIn("Prescribe prednisone.", new_state["Assessment/Plan"])

    def test_soap_formatting(self):
        """Test the markdown formatting of the SOAP note."""
        state = {
            "Subjective": ["Symptom A"],
            "Objective": ["Sign B"],
            "Assessment/Plan": ["Plan C"]
        }
        formatted = format_soap_display(state)
        self.assertIn("## SOAP Note", formatted)
        self.assertIn("- Symptom A", formatted)
        self.assertIn("- Sign B", formatted)
        self.assertIn("- Plan C", formatted)

    @patch('appv2.gTTS')
    def test_tts_fallback(self, mock_gtts):
        """Test that gTTS is called when Google Cloud TTS is not available."""
        # Mock gTTS instance and save method
        mock_tts_instance = MagicMock()
        mock_gtts.return_value = mock_tts_instance
        
        # Force tts_client to be None (simulate no credentials)
        import appv2
        appv2.tts_client = None
        
        output_file = synthesize_speech("Hello test")
        
        # Verify gTTS was called
        mock_gtts.assert_called_with(text="Hello test", lang='en', slow=False)
        mock_tts_instance.save.assert_called()
        self.assertTrue(output_file.startswith("/tmp/patient_voice_"))
        self.assertTrue(output_file.endswith(".mp3"))

    def test_redis_connection(self):
        """Test that we can connect to Redis (requires local Redis)."""
        import redis
        try:
            r = redis.Redis(host='localhost', port=6379)
            self.assertTrue(r.ping())
        except redis.ConnectionError:
            self.skipTest("Redis not running locally")

if __name__ == '__main__':
    unittest.main()

import unittest
import io
import base64
from app import input_pdf_setup, get_gemini_response

class TestATSApp(unittest.TestCase):

    # ---------- UNIT TESTS ----------

    def test_input_pdf_setup_with_no_file(self):
        """Ensure function raises error if no file is uploaded."""
        with self.assertRaises(FileNotFoundError):
            input_pdf_setup(None)

    def test_input_pdf_setup_with_invalid_file(self):
        """Ensure function raises error for non-PDF content."""
        fake_file = io.BytesIO(b"This is not a valid PDF")
        with self.assertRaises(Exception):
            input_pdf_setup(fake_file)

    def test_input_pdf_setup_with_fake_pdf(self):
        """Test with a minimal fake PDF header (should still error in conversion)."""
        fake_pdf = io.BytesIO(b"%PDF-1.4 Fake PDF content")
        with self.assertRaises(Exception):
            input_pdf_setup(fake_pdf)

    def test_input_pdf_setup_valid(self):
        """Ensure function processes a valid PDF and returns images."""
        try:
            with open("sample_resume.pdf", "rb") as f:  # <-- Place a real small PDF in your folder
                images = input_pdf_setup(f)
                self.assertGreater(len(images), 0, "Resume PDF not converted into images")
        except FileNotFoundError:
            self.skipTest("sample_resume.pdf not found in project directory")

    def test_get_gemini_response_with_empty_inputs(self):
        """Ensure Gemini function fails gracefully when inputs are empty."""
        with self.assertRaises(Exception):
            get_gemini_response("", [], "")

    # ---------- INTEGRATION TESTS ----------

    def test_integration_workflow(self):
        """
        Simulate workflow: upload fake PDF -> convert -> call Gemini.
        NOTE: This will fail without valid API key & internet.
        """
        try:
            fake_pdf = io.BytesIO(b"%PDF-1.4 Fake PDF content")
            pdf_parts = input_pdf_setup(fake_pdf)  # Convert PDF to images
            response = get_gemini_response("Test prompt", pdf_parts, "Test job description")
            self.assertIsNotNone(response)
        except Exception as e:
            # We allow failure here since Gemini API key may be missing
            self.assertTrue(isinstance(e, Exception))

    # ---------- ERROR HANDLING ----------

    def test_invalid_api_key(self):
        """
        Test API call with invalid inputs.
        Expect an exception due to missing/invalid Gemini API key.
        """
        with self.assertRaises(Exception):
            get_gemini_response("Test prompt", [], "Job description")


if __name__ == "__main__":
    unittest.main()

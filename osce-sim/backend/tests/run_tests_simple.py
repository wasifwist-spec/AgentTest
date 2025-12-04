"""
Simple non-interactive test runner for all EdAI module evaluations.
"""
import subprocess
import sys
import os

# Set PYTHONPATH to backend directory
backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
os.environ['PYTHONPATH'] = backend_path

# Get the tests directory
tests_dir = os.path.dirname(os.path.abspath(__file__))

# Test files to run - Medical accuracy tests integrated throughout
TEST_FILES = [
    # Core medical accuracy tests
    "test_medical_accuracy.py",

    # Module-specific tests with integrated medical accuracy
    ("test_worksheet_eval.py", "test_worksheet_medical.py"),
    ("test_lesson_plan_eval.py", "test_lesson_plan_medical.py"),
    "test_writing_feedback_eval.py",
    "test_presentation_eval.py",
    "test_rubric_eval.py",
    "test_text_rewriter_eval.py",
    "test_report_card_comment_eval.py"
]

print("=" * 80)
print("EdAI Platform - Running All Module Evaluation Tests")
print("=" * 80)
print()

test_number = 0
failed_tests = []
passed_tests = []

for test_entry in TEST_FILES:
    test_number += 1

    # Handle both single files and paired files (structure + medical)
    if isinstance(test_entry, tuple):
        test_files = test_entry
        test_display = f"{test_files[0]} + {test_files[1]}"
    else:
        test_files = [test_entry]
        test_display = test_entry

    print(f"[{test_number}/{len(TEST_FILES)}] Running {test_display}...")

    # Run all files in this test entry
    all_passed = True
    for test_file in test_files:
        # Get full path to test file
        test_file_path = os.path.join(tests_dir, test_file)

        # Use the venv's pytest to ensure correct environment
        pytest_path = os.path.join(backend_path, "venv", "Scripts", "pytest.exe")

        result = subprocess.run(
            [pytest_path, test_file_path, "-v", "--tb=short"],
            capture_output=False,
            env=os.environ.copy(),
            cwd=backend_path  # Run from backend directory
        )

        if result.returncode != 0:
            print(f"X {test_file} FAILED")
            all_passed = False
            # Don't break - continue with next test file

    if not all_passed:
        failed_tests.append(test_display)
        print(f"X {test_display} FAILED")
    else:
        passed_tests.append(test_display)
        print(f"OK {test_display} PASSED")

    print()

print("=" * 80)
print("TEST SUMMARY")
print("=" * 80)
print(f"Total test groups: {len(TEST_FILES)}")
print(f"Passed: {len(passed_tests)}")
print(f"Failed: {len(failed_tests)}")
print()

if failed_tests:
    print("FAILED TEST GROUPS:")
    for test in failed_tests:
        print(f"  X {test}")
    print()
    print("=" * 80)
    print("SOME TESTS FAILED - Review failures above")
    print("=" * 80)
    sys.exit(1)
else:
    print("=" * 80)
    print("OK All tests PASSED successfully!")
    print("=" * 80)

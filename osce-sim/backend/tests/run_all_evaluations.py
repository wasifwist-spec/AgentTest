"""
Master evaluation runner script for all EdAI modules.

Runs all DeepEval evaluation tests across all 7 modules and generates a comprehensive report.
"""
import sys
import subprocess
import time
from datetime import datetime
from pathlib import Path


# Test modules to run
TEST_MODULES = [
    {
        "name": "Worksheet Generator",
        "file": "test_worksheet_eval.py",
        "description": "Educational worksheet generation with questions and answers"
    },
    {
        "name": "Lesson Plan Generator",
        "file": "test_lesson_plan_eval.py",
        "description": "Comprehensive lesson plan creation"
    },
    {
        "name": "Writing Feedback",
        "file": "test_writing_feedback_eval.py",
        "description": "Detailed feedback on student writing"
    },
    {
        "name": "Presentation Generator",
        "file": "test_presentation_eval.py",
        "description": "Slide presentation generation"
    },
    {
        "name": "Rubric Generator",
        "file": "test_rubric_eval.py",
        "description": "Grading rubric creation"
    },
    {
        "name": "Text Rewriter",
        "file": "test_text_rewriter_eval.py",
        "description": "Text rewriting based on criteria"
    },
    {
        "name": "Report Card Comment",
        "file": "test_report_card_comment_eval.py",
        "description": "Report card comment generation"
    }
]


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80 + "\n")


def print_section(text):
    """Print a formatted section header."""
    print("\n" + "-" * 80)
    print(f"  {text}")
    print("-" * 80)


def run_module_tests(module_info):
    """Run tests for a single module."""
    module_name = module_info["name"]
    test_file = module_info["file"]
    description = module_info["description"]

    print_section(f"Testing: {module_name}")
    print(f"Description: {description}")
    print(f"Test file: {test_file}\n")

    start_time = time.time()

    try:
        # Run pytest with verbose output
        result = subprocess.run(
            ["pytest", test_file, "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout per module
        )

        elapsed_time = time.time() - start_time

        # Parse output
        output_lines = result.stdout.split('\n')

        # Count test results
        passed = 0
        failed = 0
        errors = 0

        for line in output_lines:
            if 'passed' in line.lower():
                # Try to extract number of passed tests
                try:
                    if ' passed' in line:
                        passed = int(line.split(' passed')[0].strip().split()[-1])
                except:
                    pass
            if 'failed' in line.lower():
                try:
                    if ' failed' in line:
                        failed = int(line.split(' failed')[0].strip().split()[-1])
                except:
                    pass
            if 'error' in line.lower():
                try:
                    if ' error' in line:
                        errors = int(line.split(' error')[0].strip().split()[-1])
                except:
                    pass

        # Print summary
        print(f"\n✓ Module completed in {elapsed_time:.1f} seconds")
        print(f"  Passed: {passed}")
        if failed > 0:
            print(f"  Failed: {failed}")
        if errors > 0:
            print(f"  Errors: {errors}")

        # Show last few lines of output (summary)
        print("\nTest Output Summary:")
        for line in output_lines[-15:]:
            if line.strip():
                print(f"  {line}")

        return {
            "module": module_name,
            "status": "PASSED" if result.returncode == 0 else "FAILED",
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "time": elapsed_time,
            "return_code": result.returncode
        }

    except subprocess.TimeoutExpired:
        elapsed_time = time.time() - start_time
        print(f"\n✗ Module TIMEOUT after {elapsed_time:.1f} seconds")
        return {
            "module": module_name,
            "status": "TIMEOUT",
            "passed": 0,
            "failed": 0,
            "errors": 1,
            "time": elapsed_time,
            "return_code": -1
        }

    except Exception as e:
        elapsed_time = time.time() - start_time
        print(f"\n✗ Module ERROR: {str(e)}")
        return {
            "module": module_name,
            "status": "ERROR",
            "passed": 0,
            "failed": 0,
            "errors": 1,
            "time": elapsed_time,
            "return_code": -1
        }


def generate_report(results, total_time):
    """Generate and print final evaluation report."""
    print_header("EVALUATION SUMMARY REPORT")

    print(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total Evaluation Time: {total_time:.1f} seconds ({total_time/60:.1f} minutes)\n")

    # Summary statistics
    total_modules = len(results)
    total_passed = sum(r["passed"] for r in results)
    total_failed = sum(r["failed"] for r in results)
    total_errors = sum(r["errors"] for r in results)

    passed_modules = sum(1 for r in results if r["status"] == "PASSED")
    failed_modules = sum(1 for r in results if r["status"] == "FAILED")
    error_modules = sum(1 for r in results if r["status"] in ["ERROR", "TIMEOUT"])

    print("MODULE STATUS SUMMARY:")
    print(f"  Total Modules: {total_modules}")
    print(f"  Passed Modules: {passed_modules}")
    print(f"  Failed Modules: {failed_modules}")
    print(f"  Error/Timeout Modules: {error_modules}")
    print()

    print("TEST CASE SUMMARY:")
    print(f"  Total Tests Passed: {total_passed}")
    print(f"  Total Tests Failed: {total_failed}")
    print(f"  Total Errors: {total_errors}")
    print()

    # Detailed results table
    print("DETAILED RESULTS:")
    print(f"{'Module':<30} {'Status':<10} {'Passed':<8} {'Failed':<8} {'Time (s)':<10}")
    print("-" * 80)

    for result in results:
        status_symbol = "✓" if result["status"] == "PASSED" else "✗"
        print(f"{result['module']:<30} {status_symbol} {result['status']:<8} {result['passed']:<8} "
              f"{result['failed']:<8} {result['time']:<10.1f}")

    print()

    # Success rate
    if total_modules > 0:
        success_rate = (passed_modules / total_modules) * 100
        print(f"Overall Success Rate: {success_rate:.1f}% ({passed_modules}/{total_modules} modules)")

        if total_passed + total_failed > 0:
            test_success_rate = (total_passed / (total_passed + total_failed)) * 100
            print(f"Test Case Success Rate: {test_success_rate:.1f}% ({total_passed}/{total_passed + total_failed} tests)")

    print()

    # Final status
    if error_modules > 0:
        print("⚠ EVALUATION COMPLETED WITH ERRORS")
    elif failed_modules > 0:
        print("⚠ EVALUATION COMPLETED WITH FAILURES")
    else:
        print("✓ ALL EVALUATIONS PASSED SUCCESSFULLY!")

    print()


def main():
    """Main evaluation runner."""
    print_header("EdAI Platform - Comprehensive Module Evaluation")
    print("Running DeepEval tests for all 7 modules\n")

    print("Modules to evaluate:")
    for i, module in enumerate(TEST_MODULES, 1):
        print(f"  {i}. {module['name']}")
    print()

    input("Press Enter to begin evaluation...")

    overall_start_time = time.time()
    results = []

    # Run each module's tests
    for i, module in enumerate(TEST_MODULES, 1):
        print(f"\n{'='*80}")
        print(f"  Module {i}/{len(TEST_MODULES)}")
        print(f"{'='*80}")

        result = run_module_tests(module)
        results.append(result)

        # Brief pause between modules
        time.sleep(1)

    overall_elapsed_time = time.time() - overall_start_time

    # Generate final report
    generate_report(results, overall_elapsed_time)

    # Save report to file
    report_file = Path(__file__).parent / f"evaluation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    print(f"\nSaving detailed report to: {report_file}")

    with open(report_file, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("EdAI Platform - Module Evaluation Report\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total Evaluation Time: {overall_elapsed_time:.1f} seconds\n\n")

        f.write("RESULTS:\n")
        f.write("-" * 80 + "\n")
        for result in results:
            f.write(f"\n{result['module']}:\n")
            f.write(f"  Status: {result['status']}\n")
            f.write(f"  Tests Passed: {result['passed']}\n")
            f.write(f"  Tests Failed: {result['failed']}\n")
            f.write(f"  Errors: {result['errors']}\n")
            f.write(f"  Time: {result['time']:.1f}s\n")

    print(f"✓ Report saved successfully\n")

    # Return exit code based on results
    if any(r["status"] != "PASSED" for r in results):
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Evaluation interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n✗ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

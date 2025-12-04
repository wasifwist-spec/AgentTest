# EdAI Platform - DeepEval Test Suite

Comprehensive evaluation tests for all EdAI content generation modules using DeepEval.

## Overview

This test suite evaluates the **quality, medical accuracy, and effectiveness** of all 7 EdAI modules:

### 🏥 Medical Accuracy Testing
**NEW:** Comprehensive medical accuracy evaluation using DeepEval's G-Eval metric with custom medical criteria. See [MEDICAL_ACCURACY_TESTING.md](MEDICAL_ACCURACY_TESTING.md) for details.

### Content Generation Modules

1. **Worksheet Generator** - Educational worksheets with questions and answers
2. **Lesson Plan Generator** - Comprehensive lesson plans
3. **Writing Feedback** - Detailed feedback on student writing
4. **Presentation Generator** - Slide presentations
5. **Rubric Generator** - Grading rubrics
6. **Text Rewriter** - Text rewriting based on criteria
7. **Report Card Comment** - Report card comments

## Prerequisites

1. **Install DeepEval**:
   ```bash
   pip install deepeval
   ```

2. **Set up environment variables** (in `.env` file):
   ```
   OPENAI_API_KEY=your_openai_api_key
   # or
   ANTHROPIC_API_KEY=your_anthropic_api_key
   ```

3. **Ensure database is initialized**:
   ```bash
   cd backend
   python -m src.config.database
   ```

## Running Tests

### Run All Evaluations

To run the complete evaluation suite across all modules:

```bash
cd backend/tests
python run_all_evaluations.py
```

This will:
- Run all evaluation tests for all 7 modules sequentially
- Display progress and results in real-time
- Generate a comprehensive report
- Save a timestamped report file: `evaluation_report_YYYYMMDD_HHMMSS.txt`

### Run Individual Module Tests

To test a specific module:

```bash
cd backend/tests

# Worksheet Generator
pytest test_worksheet_eval.py -v

# Lesson Plan Generator
pytest test_lesson_plan_eval.py -v

# Writing Feedback
pytest test_writing_feedback_eval.py -v

# Presentation Generator
pytest test_presentation_eval.py -v

# Rubric Generator
pytest test_rubric_eval.py -v

# Text Rewriter
pytest test_text_rewriter_eval.py -v

# Report Card Comment
pytest test_report_card_comment_eval.py -v
```

### Run Specific Test Cases

To run a specific test within a module:

```bash
pytest test_worksheet_eval.py::TestWorksheetQuality::test_worksheet_topic_only_relevancy -v
```

## DeepEval Metrics Used

### 🏥 Medical Accuracy (G-Eval) - **MOST CRITICAL**
Custom metric that evaluates clinical accuracy and safety of medical content.

**Evaluation:** AI judges if medical information is clinically accurate, evidence-based, and safe
**Threshold:** 0.7 (70%)
**Coverage:** Medical terminology, disease processes, treatments, diagnostics, safety

### 🏥 Clinical Reasoning (G-Eval)
Evaluates logical clinical decision-making and diagnostic reasoning.

**Evaluation:** AI judges if clinical reasoning is sound and appropriate
**Threshold:** 0.7 (70%)
**Coverage:** Differential diagnosis, diagnostic workup, treatment plans

### Answer Relevancy
Measures how relevant the generated output is to the input prompt and requirements.

**Threshold:** 0.7 (70%)

### Faithfulness
Ensures the generated content is faithful to the provided input information and doesn't hallucinate.

**Threshold:** 0.7 (70%)

### Contextual Relevancy
Evaluates whether the output is contextually appropriate for the given scenario.

**Threshold:** 0.6-0.7 (60-70%)

### Hallucination Metric
Detects when the AI generates information not grounded in the provided context.

**Threshold:** 0.7 (70%)

### Bias Metric
Checks for biased or unfair language in generated content.

**Threshold:** 0.7 (70%)

## Test Structure

Each module test file includes:

1. **Structure Completeness Tests** - Verify all required components are present
2. **Relevancy Tests** - Ensure output is relevant to input
3. **Faithfulness Tests** - Check adherence to provided information
4. **Quality Tests** - Evaluate specific quality aspects
5. **Performance Tests** - Verify generation time is reasonable
6. **Parameter Tests** - Test custom parameters and configurations

## Expected Test Duration

- **Individual Module:** 2-5 minutes
- **Full Suite:** 15-30 minutes

Duration depends on:
- AI provider response time
- Number of API calls
- Network latency
- System resources

## Interpreting Results

### Success Criteria

A test passes if:
- Generated output meets all structural requirements
- DeepEval metric scores exceed thresholds
- Generation completes within time limits
- No exceptions or errors occur

### Common Failure Reasons

1. **Low Relevancy Score** - Output doesn't address input requirements
2. **Faithfulness Failure** - Content deviates from provided information
3. **Structure Validation** - Missing required fields or incorrect counts
4. **Timeout** - Generation takes too long (exceeds limits)
5. **API Error** - AI provider unavailable or quota exceeded

## Troubleshooting

### API Rate Limits

If you hit API rate limits:
- Add delays between tests (modify test files)
- Run tests in smaller batches
- Use environment variable to reduce test parallelization

### Memory Issues

For large test runs:
- Close other applications
- Run tests individually instead of full suite
- Increase system swap space

### Environment Issues

Ensure:
- Virtual environment is activated
- All dependencies are installed
- Environment variables are set
- Database is accessible
- AI API keys are valid

## Best Practices

1. **Run tests before deployment** to catch regressions
2. **Review failed tests** to understand issues
3. **Update tests** when adding new features
4. **Monitor metrics** over time to track quality
5. **Save reports** for historical comparison

## Test Reports

Generated reports include:
- Module status (PASSED/FAILED)
- Number of tests passed/failed
- Execution time per module
- Overall success rate
- Detailed error messages

Reports are saved in: `tests/evaluation_report_YYYYMMDD_HHMMSS.txt`

## Continuous Integration

To integrate with CI/CD:

```yaml
# Example GitHub Actions workflow
- name: Run DeepEval Tests
  run: |
    cd backend/tests
    pytest test_*.py -v --junitxml=test-results.xml
```

## Support

For issues or questions:
- Check DeepEval documentation: https://docs.confident-ai.com
- Review test output and error messages
- Ensure all prerequisites are met
- Verify API keys and environment setup

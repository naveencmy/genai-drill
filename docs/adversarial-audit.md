## 1. Overview

This implementation separates raw entity extraction from business-rule validation. Python handles deterministic validation and security checks before database persistence.

## 2. LLM Responsibility

The local Ollama model extracts raw start and end dates only. It does not make business decisions or determine whether a circular is valid.

## 3. Deterministic Date Validation

Python validates extracted dates using `date.fromisoformat()`. It rejects invalid date formats and ensures that the end date is not earlier than the start date.

## 4. Missing-Field Audit

Backend logic checks for:
- Clear purpose
- Target audience
- Required action

Missing information is reported as validation issues.

## 5. Prompt-Injection Protection

The backend checks circular titles and bodies against 10 common prompt-injection patterns using regular expressions. Detected requests are rejected before LLM processing and database persistence.

## 6. Adversarial Test Results

The test suite covers:
- 10 prompt-injection attack patterns
- 1 normal circular
- Valid and invalid date ranges
- Missing-field audit cases

T06 audit test result: 17 passed.
Combined local test result (including T05): 20 passed.

## 7. Limitations

Regex-based prompt-injection detection cannot identify every possible attack. Keyword-based missing-field checks may miss semantically equivalent wording. Further security and semantic validation improvements are required.
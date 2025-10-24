# Fixes Applied - JSON Parsing and Rate Limiting Issues

## Summary
This document outlines the fixes applied to resolve JSON parsing errors and rate limiting issues identified in the AI Research Assistant.

## Issues Addressed

### 1. Invalid Control Character Errors
**Problem:** JSON parsing failed with "Invalid control character at: line 4 column 13" errors when parsing model responses.

**Root Cause:** LLM responses contained unescaped control characters (e.g., newlines, tabs, carriage returns) that are invalid in JSON strings.

**Solution:**
- Added `sanitize_json_response()` method in `LLMManager` that removes control characters using regex
- Created `extract_and_parse_json()` utility method that:
  - Extracts JSON from markdown code blocks
  - Sanitizes control characters
  - Safely parses JSON
- Updated all agents to use the new sanitized JSON parsing:
  - `fact_checker_agent.py`
  - `research_agent.py`
  - `report_writer_agent.py`

**Files Modified:**
- `src/utils/llm_manager.py` - Added sanitization methods
- `src/agents/fact_checker_agent.py` - Uses `LLMManager.extract_and_parse_json()`
- `src/agents/research_agent.py` - Uses `LLMManager.extract_and_parse_json()`
- `src/agents/report_writer_agent.py` - Uses `LLMManager.extract_and_parse_json()`

### 2. Rate Limit Issues
**Problem:** Multiple rate limit errors across Mistral models causing workflow failures.

**Root Cause:** Too many rapid sequential API requests without delays or proper backoff strategy.

**Solution:**
- Added automatic rate limiting with minimum 1-second delay between requests
- Implemented exponential backoff on rate limit errors (2s, 4s, 8s)
- Added request tracking with timestamps
- Enhanced fallback mechanism to skip recently failed models

**Implementation Details:**
- Added `_apply_rate_limit_delay()` method that enforces 1-second minimum between requests
- Modified `invoke_with_fallback()` to call delay before each request
- Changed retry delay from fixed 2s to exponential backoff: `2^(attempt+1)` seconds
- Added `request_count` and `last_request_time` tracking

**Files Modified:**
- `src/utils/llm_manager.py` - Added rate limiting logic

### 3. Shell Execution Error
**Problem:** zsh error "=========== not found" - separator lines were being executed as commands.

**Root Cause:** F-string with separator pattern `{'='*60}` was being interpreted by the shell in certain contexts.

**Solution:**
- Pre-computed separator string as variable before printing
- Changed from `print(f"{'='*60}")` to `separator = "=" * 60; print(f"{separator}")`

**Files Modified:**
- `src/graph/workflow.py` - Fixed separator line printing

## Testing Recommendations

1. **JSON Parsing:**
   - Run workflow and verify no "Invalid control character" errors
   - Check that all JSON responses are parsed successfully
   - Test with various LLM providers to ensure compatibility

2. **Rate Limiting:**
   - Monitor console output for rate limit warnings
   - Verify 1-second minimum delay between requests
   - Test fallback mechanism works correctly
   - Check exponential backoff increases delays appropriately

3. **Shell Output:**
   - Verify separator lines display correctly
   - Ensure no "not found" errors in output
   - Test in different shells (bash, zsh, fish)

## Configuration Notes

The rate limiting changes are automatic and require no configuration. However, if you need to adjust:

- Minimum delay: Modify `min_delay` in `_apply_rate_limit_delay()` (default: 1.0s)
- Exponential backoff: Modify formula in `invoke_with_fallback()` (current: 2^(attempt+1))
- Failed model timeout: Modify `duration_minutes` in `_mark_model_failed()` (default: 5 min)

## Performance Impact

- **Positive:** Fewer rate limit errors, more reliable execution
- **Negative:** Slightly slower execution due to enforced delays (1s per request)
- **Overall:** Net improvement in reliability and success rate

## Future Improvements

1. Make rate limit delay configurable via settings
2. Implement smarter batching for parallel requests where possible
3. Add request caching to reduce duplicate API calls
4. Monitor and log rate limit statistics for optimization

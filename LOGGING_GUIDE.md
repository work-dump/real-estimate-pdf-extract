# OpenAI Extraction Logging Guide

## Overview
The OpenAI extractor now includes comprehensive logging to track all interactions with the OpenAI API, including the exact input text sent to the model.

## Log File Location
- **Directory**: `logs/`
- **Filename Pattern**: `openai_extraction_YYYYMMDD.log`
- **Example**: `logs/openai_extraction_20250901.log`

## What Gets Logged

### 1. **Extraction Process Start**
```
=== Starting OpenAI Extraction ===
Original text length: 4476 characters
Truncated text length: 3000 characters
```

### 2. **Input Text to OpenAI** ⭐ **(This is what you requested)**
```
=== INPUT TEXT TO OPENAI ===
Raw extracted PDF text:
--------------------------------------------------
OFFERING MEMORANDUM
OUTPARCEL TO KROGER-ANCHORED AUTUMN CREEK VILLAGE
Wendy's
Friendswood, TX (Houston MSA)
[... full extracted text from PDF ...]
--------------------------------------------------
```

### 3. **Full Prompt Sent to OpenAI**
```
=== FULL PROMPT TO OPENAI ===
Extract the following information from this real estate document:

[PDF text content]

Return a JSON object with these exact fields:
{
  "price": "property price with currency symbol",
  "address": "full property address",
  ...
}
==================================================
```

### 4. **OpenAI API Response**
```
=== OPENAI RESPONSE ===
Response content: {"price": "$1,250,000", "address": "123 Main St", ...}
Tokens used: 450
==================================================
```

### 5. **Parsed Results**
```
=== PARSED RESULTS ===
price: $1,250,000
address: 123 Main Street, Houston, TX
tenant: Wendy's International
agent_name: John Smith
...
```

### 6. **Extraction Metrics**
```
=== EXTRACTION METRICS ===
Overall confidence: 90%
Tokens used: 450
Estimated cost: $0.0012
=== Extraction completed successfully ===
```

### 7. **Error Logging** (if API call fails)
```
=== EXTRACTION FAILED ===
Error: API key not found
==================================================
```

## Log File Features

- **Daily Rotation**: New log file created each day
- **Timestamped Entries**: Each log entry includes precise timestamp
- **Console Output**: Logs also appear in console for real-time monitoring
- **Structured Format**: Clear sections with separators for easy reading

## How to Use the Logs

### 1. **Monitor API Usage**
Track token consumption and costs:
```bash
grep "Tokens used" logs/openai_extraction_*.log
grep "Estimated cost" logs/openai_extraction_*.log
```

### 2. **Debug Extraction Issues**
See exactly what text was sent to OpenAI:
```bash
grep -A 20 "INPUT TEXT TO OPENAI" logs/openai_extraction_*.log
```

### 3. **Analyze API Responses**
Check what OpenAI returned:
```bash
grep -A 5 "OPENAI RESPONSE" logs/openai_extraction_*.log
```

### 4. **Review Processing History**
View all extractions for a specific day:
```bash
cat logs/openai_extraction_20250901.log
```

## Log File Structure Example

```
2025-09-01 10:30:15,123 - OpenAIExtractor - INFO - === Starting OpenAI Extraction ===
2025-09-01 10:30:15,124 - OpenAIExtractor - INFO - Original text length: 4476 characters
2025-09-01 10:30:15,125 - OpenAIExtractor - INFO - Truncated text length: 3000 characters
2025-09-01 10:30:15,126 - OpenAIExtractor - INFO - === INPUT TEXT TO OPENAI ===
2025-09-01 10:30:15,127 - OpenAIExtractor - INFO - Raw extracted PDF text:
2025-09-01 10:30:15,128 - OpenAIExtractor - INFO - --------------------------------------------------
2025-09-01 10:30:15,129 - OpenAIExtractor - INFO - [Full PDF text content here]
2025-09-01 10:30:15,130 - OpenAIExtractor - INFO - --------------------------------------------------
...
```

## Benefits

1. **🔍 Debug Issues**: See exactly what text was processed
2. **💰 Cost Tracking**: Monitor API usage and costs
3. **📊 Performance Analysis**: Track processing times and success rates
4. **🔧 Optimization**: Identify patterns to improve extraction
5. **📝 Audit Trail**: Complete record of all API interactions

## Privacy Note

Log files contain the full text content of processed PDFs. Ensure proper security measures for sensitive documents:
- Restrict access to the `logs/` directory
- Consider log rotation and cleanup policies
- Be aware of confidential information in log files

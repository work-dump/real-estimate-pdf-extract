# PDF Information Extractor - Usage Guide

## Quick Start

1. **Run the test to verify everything works**:
   ```bash
   python test_extraction.py
   ```

2. **Launch the GUI application**:
   ```bash
   python ui.py
   ```

3. **For OpenAI API usage**:
   - Create a `.env` file in the project root
   - Add your OpenAI API key: `OPENAI_API_KEY=your_key_here`

## Features Demonstrated in POC

### ✅ Implemented Features:
- **PDF Text Extraction**: Uses pdfplumber for robust text extraction
- **Logo Extraction**: Automatically extracts first image and saves to `res/[pdf_name]/logo.png`
- **Dual Extraction Methods**:
  - **NER (Traditional)**: Fast, regex-based pattern matching
  - **OpenAI API**: AI-powered intelligent extraction
- **User Interface**: Clean PySide6 GUI with progress tracking
- **Results Display**: Shows extracted data with confidence scores

### 📊 Test Results with Sample PDF:
- **Text Extraction**: ✅ 4,476 characters extracted
- **Logo Extraction**: ✅ Saved to `res/Wendy's - Friendswood, TX/logo.png`
- **NER Extraction**: ✅ Working with confidence scoring
- **Data Fields**: Price, address, tenant, agent info, property details

## UI Walkthrough

1. **File Selection**: Click "Select PDF File" and choose your PDF
2. **Method Selection**: Choose between "NER (Traditional)" or "OpenAI API"
3. **Processing**: Click "Process PDF" and watch the progress
4. **Results**: View extracted information and processing details

## Extracted Information

The tool identifies and extracts:
- **Property Price**: Dollar amounts and pricing information
- **Property Address**: Street addresses and locations
- **Tenant Information**: Current occupants or "Vacant" status
- **Agent Details**: Name, phone, email of listing agent
- **Property Type**: Retail, office, restaurant, etc.
- **Square Footage**: Property size information

## File Organization

```
pdf-extract-edit/
├── ui.py                    # Main GUI application
├── pdf_processor.py         # Core PDF processing
├── ner_extractor.py         # Traditional NER extraction
├── openai_extractor.py      # OpenAI API extraction
├── test_extraction.py       # Test script
├── requirements.txt         # Dependencies
├── setup.py                # Setup script
├── README.md               # Full documentation
├── USAGE_GUIDE.md          # This file
├── .env                    # Environment variables (create manually)
└── res/                    # Extracted logos (organized by PDF name)
    └── [PDF_NAME]/
        └── logo.png
```

## Troubleshooting

### Common Issues:

1. **"No module named 'PySide6'"**
   - Run: `pip install PySide6 --user`

2. **"No text content could be extracted"**
   - PDF might be image-based (scanned)
   - Try a different PDF file

3. **"Failed to connect to OpenAI API"**
   - Check your `.env` file has valid API key
   - Ensure internet connection

4. **Low confidence scores**
   - Normal for varied document formats
   - Try OpenAI method for better accuracy

### Performance Notes:
- **NER Method**: Very fast (~1-2 seconds per PDF)
- **OpenAI Method**: Slower (~5-10 seconds per PDF) but more accurate
- **Logo Extraction**: Always attempts to extract first image found

## Next Steps for Full Implementation

This POC demonstrates core functionality. For production use, consider adding:
- Password-protected PDF handling via Excel database
- Batch processing capabilities
- Logo replacement functionality
- Advanced confidence scoring
- Export capabilities (CSV, JSON)
- Custom extraction rules configuration

## Cost Considerations

- **NER Method**: Free to use
- **OpenAI API**: ~$0.01-0.10 per PDF depending on content length
- **Hybrid Approach**: Use NER first, OpenAI for low-confidence cases

# PDF Information Extractor - Proof of Concept

A Python application that extracts information and logos from real estate PDF documents using both traditional NER algorithms and OpenAI API.

## Features

- **Dual Extraction Methods**:
  - Traditional NER (Named Entity Recognition) using regex patterns
  - OpenAI API integration for intelligent extraction
- **Logo Extraction**: Automatically extracts the first image (logo) from PDFs
- **User-Friendly GUI**: Built with PySide6 for easy operation
- **Real-time Processing**: Background processing with progress updates
- **Comprehensive Results**: Displays extracted data with confidence scores

## Extracted Information

The tool extracts the following information from real estate PDFs:
- Property price
- Property address
- Current tenant information
- Listing agent name
- Agent contact details (phone, email)
- Property type
- Square footage

## Installation

1. **Clone or download the project**
2. **Run the setup script**:
   ```bash
   python setup.py
   ```
   This will:
   - Install all required dependencies
   - Create necessary directories
   - Set up environment file template

3. **Configure OpenAI API (Optional)**:
   - Edit the `.env` file created during setup
   - Add your OpenAI API key:
     ```
     OPENAI_API_KEY=your_actual_api_key_here
     ```

## Usage

1. **Start the application**:
   ```bash
   python ui.py
   ```

2. **Select a PDF file** using the "Select PDF File" button

3. **Choose extraction method**:
   - **NER (Traditional)**: Fast, free, regex-based extraction
   - **OpenAI API**: More accurate, requires API key, costs per use

4. **Click "Process PDF"** to start extraction

5. **View results** in the application window:
   - Left panel: Extracted information
   - Right panel: Processing details and confidence scores

## Project Structure

```
pdf-extract-edit/
├── ui.py                 # Main GUI application
├── pdf_processor.py      # PDF text and logo extraction core
├── ner_extractor.py      # Traditional NER-based extraction
├── openai_extractor.py   # OpenAI API-based extraction
├── requirements.txt      # Python dependencies
├── setup.py             # Setup and installation script
├── .env                 # Environment variables (created during setup)
├── res/                 # Folder for extracted logos (organized by PDF name)
└── sample_pdfs/         # Sample PDF files for testing
    └── Wendy's - Friendswood, TX.pdf
```

## Dependencies

- **PySide6**: GUI framework
- **PyMuPDF**: PDF processing and image extraction
- **pdfplumber**: Advanced text extraction
- **OpenAI**: API client for AI-powered extraction
- **python-dotenv**: Environment variable management
- **Pillow**: Image processing support

## How It Works

### PDF Processing
1. **Text Extraction**: Uses pdfplumber to extract text content from PDF pages
2. **Logo Extraction**: Uses PyMuPDF to extract the first image found (assumed to be the logo)
3. **File Organization**: Saves logos in `res/[pdf_filename]/` folders

### NER Extraction Method
- Uses regex patterns to identify common real estate information
- Fast processing with no external API calls
- Provides confidence scores based on pattern matching quality
- Cost: Free

### OpenAI API Method
- Sends extracted text to OpenAI's GPT model
- Uses optimized prompts for real estate document processing
- Provides high-accuracy extraction with context understanding
- Cost: ~$0.01-0.10 per PDF (depending on content length)

## Limitations (POC Version)

- No password-protected PDF handling
- No batch processing
- No logo replacement functionality
- Limited to first image extraction only
- Basic error handling

## Future Enhancements

- Password protection support via Excel database
- Batch processing capabilities
- Logo replacement functionality
- Advanced confidence scoring
- Export capabilities (CSV, JSON)
- Custom extraction rules configuration

## Troubleshooting

### Common Issues

1. **"Failed to connect to OpenAI API"**
   - Check your `.env` file has a valid OpenAI API key
   - Ensure you have internet connectivity

2. **"No text content could be extracted"**
   - PDF might be image-based (scanned document)
   - Try a different PDF file

3. **Import errors**
   - Run `python setup.py` to install all dependencies
   - Ensure you're using Python 3.8 or higher

### Performance Tips

- Use NER method for faster processing when high accuracy isn't critical
- Use OpenAI method for complex or varied document formats
- Keep PDF files under 10MB for optimal performance

## License

This is a proof-of-concept project. Please ensure compliance with OpenAI's usage policies when using the API integration.

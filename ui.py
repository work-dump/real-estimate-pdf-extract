import sys
import os
from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QComboBox, QFileDialog,
    QProgressBar, QMessageBox, QGroupBox, QGridLayout, QSplitter
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QFont, QPixmap

from pdf_processor import PDFProcessor
from ner_extractor import NERExtractor
from openai_extractor import OpenAIExtractor


class ProcessingThread(QThread):
    """Background thread for PDF processing to avoid UI freezing"""
    
    progress_update = Signal(str)
    processing_complete = Signal(dict)
    error_occurred = Signal(str)
    
    def __init__(self, pdf_path, extraction_method):
        super().__init__()
        self.pdf_path = pdf_path
        self.extraction_method = extraction_method
        
    def run(self):
        try:
            self.progress_update.emit("Initializing processors...")
            
            # Initialize processors
            pdf_processor = PDFProcessor()
            
            if self.extraction_method == "NER":
                extractor = NERExtractor()
            else:  # OpenAI
                extractor = OpenAIExtractor()
                self.progress_update.emit("Testing OpenAI API connection...")
                if not extractor.test_connection():
                    self.error_occurred.emit("Failed to connect to OpenAI API. Check your API key in .env file.")
                    return
            
            self.progress_update.emit("Extracting text and logo from PDF...")
            
            # Process PDF
            text_content, logo_path = pdf_processor.extract_text_and_logo(self.pdf_path)
            
            if not text_content:
                self.error_occurred.emit("No text content could be extracted from the PDF.")
                return
            
            self.progress_update.emit(f"Extracting information using {self.extraction_method}...")
            
            # Extract information
            extraction_result = extractor.extract_information(text_content)
            
            # Combine results
            result = {
                'pdf_path': self.pdf_path,
                'logo_path': logo_path,
                'text_content': text_content,
                'extraction_result': extraction_result,
                'method': self.extraction_method
            }
            
            self.progress_update.emit("Processing completed successfully!")
            self.processing_complete.emit(result)
            
        except Exception as e:
            self.error_occurred.emit(f"Error during processing: {str(e)}")


class PDFExtractorUI(QMainWindow):
    """Main UI for PDF information extractor"""
    
    def __init__(self):
        super().__init__()
        self.current_result = None
        self.processing_thread = None
        self.init_ui()
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("PDF Information Extractor - POC")
        self.setGeometry(100, 100, 1200, 800)
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Create UI sections
        self.create_header_section(main_layout)
        self.create_control_section(main_layout)
        self.create_progress_section(main_layout)
        self.create_results_section(main_layout)
        
        # Status bar
        self.statusBar().showMessage("Ready to process PDF files")
        
    def create_header_section(self, parent_layout):
        """Create header section with title and description"""
        header_group = QGroupBox("PDF Information Extractor")
        header_layout = QVBoxLayout(header_group)
        
        title_label = QLabel("Real Estate PDF Information Extractor - Proof of Concept")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        
        description_label = QLabel(
            "This tool extracts information and logos from real estate PDF documents using "
            "traditional NER algorithms or OpenAI API. Select a PDF file and choose your preferred extraction method."
        )
        description_label.setWordWrap(True)
        description_label.setAlignment(Qt.AlignCenter)
        
        header_layout.addWidget(title_label)
        header_layout.addWidget(description_label)
        parent_layout.addWidget(header_group)
        
    def create_control_section(self, parent_layout):
        """Create control section with file selection and method choice"""
        control_group = QGroupBox("Processing Controls")
        control_layout = QGridLayout(control_group)
        
        # File selection
        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet("QLabel { border: 1px solid gray; padding: 5px; background-color: #f0f0f0; }")
        self.select_file_btn = QPushButton("Select PDF File")
        self.select_file_btn.clicked.connect(self.select_pdf_file)
        
        # Method selection
        method_label = QLabel("Extraction Method:")
        self.method_combo = QComboBox()
        self.method_combo.addItems(["NER (Traditional)", "OpenAI API"])
        self.method_combo.setCurrentText("NER (Traditional)")
        
        # Process button
        self.process_btn = QPushButton("Process PDF")
        self.process_btn.clicked.connect(self.process_pdf)
        self.process_btn.setEnabled(False)
        self.process_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 8px; }")
        
        # Layout controls
        control_layout.addWidget(QLabel("PDF File:"), 0, 0)
        control_layout.addWidget(self.file_label, 0, 1)
        control_layout.addWidget(self.select_file_btn, 0, 2)
        
        control_layout.addWidget(method_label, 1, 0)
        control_layout.addWidget(self.method_combo, 1, 1)
        control_layout.addWidget(self.process_btn, 1, 2)
        
        parent_layout.addWidget(control_group)
        
    def create_progress_section(self, parent_layout):
        """Create progress section"""
        progress_group = QGroupBox("Processing Status")
        progress_layout = QVBoxLayout(progress_group)
        
        self.progress_label = QLabel("Ready to process...")
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        
        progress_layout.addWidget(self.progress_label)
        progress_layout.addWidget(self.progress_bar)
        
        parent_layout.addWidget(progress_group)
        
    def create_results_section(self, parent_layout):
        """Create results display section"""
        results_group = QGroupBox("Extraction Results")
        results_layout = QHBoxLayout(results_group)
        
        # Create splitter for resizable sections
        splitter = QSplitter(Qt.Horizontal)
        
        # Left side: Extracted information
        info_widget = QWidget()
        info_layout = QVBoxLayout(info_widget)
        
        info_title = QLabel("Extracted Information")
        info_title.setFont(QFont("Arial", 12, QFont.Bold))
        info_layout.addWidget(info_title)
        
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setPlaceholderText("Extracted information will appear here after processing...")
        info_layout.addWidget(self.results_text, 1)  # Give it stretch factor to match logo panel
        
        # Right side: Extracted logo display
        logo_widget = QWidget()
        logo_layout = QVBoxLayout(logo_widget)
        
        logo_title = QLabel("Extracted Logo")
        logo_title.setFont(QFont("Arial", 12, QFont.Bold))
        logo_title.setAlignment(Qt.AlignCenter)
        logo_layout.addWidget(logo_title)
        
        # Logo display label
        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #ccc;
                border-radius: 10px;
                background-color: #f9f9f9;
                min-height: 300;
                color: #666;
            }
        """)
        self.logo_label.setText("Logo will appear here after processing...")
        self.logo_label.setScaledContents(False)  # Don't scale contents, maintain aspect ratio
        logo_layout.addWidget(self.logo_label, 1)  # Give it stretch factor to match text panel
        
        # Logo info label
        self.logo_info_label = QLabel("")
        self.logo_info_label.setAlignment(Qt.AlignCenter)
        self.logo_info_label.setStyleSheet("QLabel { color: #666; font-size: 10px; }")
        logo_layout.addWidget(self.logo_info_label)
        
        # Add widgets to splitter
        splitter.addWidget(info_widget)
        splitter.addWidget(logo_widget)
        splitter.setSizes([600, 400])  # Set initial sizes
        
        results_layout.addWidget(splitter)
        parent_layout.addWidget(results_group)
        
    def select_pdf_file(self):
        """Handle PDF file selection"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select PDF File",
            "",
            "PDF Files (*.pdf);;All Files (*)"
        )
        
        if file_path:
            self.file_label.setText(Path(file_path).name)
            self.file_label.setProperty("file_path", file_path)
            self.process_btn.setEnabled(True)
            self.statusBar().showMessage(f"Selected: {Path(file_path).name}")
            
    def process_pdf(self):
        """Start PDF processing"""
        file_path = self.file_label.property("file_path")
        if not file_path or not os.path.exists(file_path):
            QMessageBox.warning(self, "Error", "Please select a valid PDF file.")
            return
            
        # Get extraction method
        method_text = self.method_combo.currentText()
        extraction_method = "NER" if "NER" in method_text else "OpenAI"
        
        # Disable controls during processing
        self.process_btn.setEnabled(False)
        self.select_file_btn.setEnabled(False)
        self.method_combo.setEnabled(False)
        
        # Show progress bar
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        
        # Clear previous results
        self.results_text.clear()
        self.logo_label.clear()
        self.logo_label.setText("Logo will appear here after processing...")
        self.logo_info_label.setText("")
        
        # Start processing thread
        self.processing_thread = ProcessingThread(file_path, extraction_method)
        self.processing_thread.progress_update.connect(self.update_progress)
        self.processing_thread.processing_complete.connect(self.processing_finished)
        self.processing_thread.error_occurred.connect(self.processing_error)
        self.processing_thread.start()
        
    def update_progress(self, message):
        """Update progress display"""
        self.progress_label.setText(message)
        self.statusBar().showMessage(message)
        
    def processing_finished(self, result):
        """Handle successful processing completion"""
        self.current_result = result
        
        # Hide progress bar
        self.progress_bar.setVisible(False)
        self.progress_label.setText("Processing completed successfully!")
        
        # Re-enable controls
        self.process_btn.setEnabled(True)
        self.select_file_btn.setEnabled(True)
        self.method_combo.setEnabled(True)
        
        # Display results
        self.display_results(result)
        
        self.statusBar().showMessage("Processing completed successfully!")
        
    def processing_error(self, error_message):
        """Handle processing errors"""
        # Hide progress bar
        self.progress_bar.setVisible(False)
        self.progress_label.setText("Processing failed!")
        
        # Re-enable controls
        self.process_btn.setEnabled(True)
        self.select_file_btn.setEnabled(True)
        self.method_combo.setEnabled(True)
        
        # Show error message
        QMessageBox.critical(self, "Processing Error", error_message)
        self.statusBar().showMessage("Processing failed!")
        
    def display_results(self, result):
        """Display extraction results in the UI"""
        extraction_result = result['extraction_result']
        extracted_data = extraction_result['extracted_data']
        method = extraction_result['method']
        
        # Format extracted information
        info_text = f"=== EXTRACTED INFORMATION ===\n"
        info_text += f"Method Used: {method}\n\n"
        
        field_labels = {
            'price': 'Price',
            'address': 'Address',
            'tenant': 'Tenant',
            'agent_name': 'Agent Name',
            'agent_phone': 'Agent Phone',
            'agent_email': 'Agent Email',
            'property_type': 'Property Type',
            'square_footage': 'Square Footage'
        }
        
        for field, value in extracted_data.items():
            label = field_labels.get(field, field.replace('_', ' ').title())
            info_text += f"{label}: {value}\n"
        
        # Add logo information
        info_text += f"\nLogo Status: "
        if result['logo_path']:
            if "Error" in str(result['logo_path']):
                info_text += f"Error - {result['logo_path']}\n"
            else:
                info_text += f"Extracted and saved to: {result['logo_path']}\n"
        else:
            info_text += "No logo found in PDF\n"
        
        self.results_text.setText(info_text)
        
        # Display the extracted logo
        self.display_logo(result['logo_path'])
        
    def display_logo(self, logo_path):
        """Display the extracted logo in the UI"""
        if not logo_path or "Error" in str(logo_path):
            # Show error or no logo found
            self.logo_label.clear()
            self.logo_label.setText("❌ Logo extraction failed")
            self.logo_label.setStyleSheet("""
                QLabel {
                    border: 2px dashed #f44336;
                    border-radius: 10px;
                    background-color: #ffebee;
                    min-height: 300px;
                    color: #f44336;
                    font-size: 14px;
                }
            """)
            self.logo_info_label.setText("No logo found or extraction failed")
            return
            
        if not os.path.exists(logo_path):
            self.logo_label.clear()
            self.logo_label.setText("❌ Logo file not found")
            self.logo_label.setStyleSheet("""
                QLabel {
                    border: 2px dashed #ff9800;
                    border-radius: 10px;
                    background-color: #fff3e0;
                    min-height: 300px;
                    color: #ff9800;
                    font-size: 14px;
                }
            """)
            self.logo_info_label.setText(f"File not found: {logo_path}")
            return
            
        try:
            # Load and display the logo
            pixmap = QPixmap(logo_path)
            if pixmap.isNull():
                self.logo_label.clear()
                self.logo_label.setText("❌ Invalid image format")
                self.logo_label.setStyleSheet("""
                    QLabel {
                        border: 2px dashed #f44336;
                        border-radius: 10px;
                        background-color: #ffebee;
                        min-height: 300px;
                        color: #f44336;
                        font-size: 14px;
                    }
                """)
                self.logo_info_label.setText("Could not load image")
                return
            
            # Scale the pixmap to fit the available space while maintaining aspect ratio
            available_size = self.logo_label.size()
            
            # If the label hasn't been rendered yet, use reasonable defaults
            if available_size.width() < 50 or available_size.height() < 50:
                max_width = 300
                max_height = 300
            else:
                # Reserve some space for borders and padding
                max_width = max(200, available_size.width() - 20)
                max_height = max(200, available_size.height() - 40)  # Extra space for borders
            
            scaled_pixmap = pixmap.scaled(
                max_width, max_height,
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            
            # Set the pixmap and update styling for success
            self.logo_label.setPixmap(scaled_pixmap)
            self.logo_label.setStyleSheet("""
                QLabel {
                    border: 2px solid #4CAF50;
                    border-radius: 10px;
                    background-color: #f1f8e9;
                    min-height: 300px;
                }
            """)
            
            # Show logo information
            file_size = os.path.getsize(logo_path)
            size_text = f"{file_size / 1024:.1f} KB" if file_size < 1024*1024 else f"{file_size / (1024*1024):.1f} MB"
            self.logo_info_label.setText(f"✅ Logo extracted • {pixmap.width()}×{pixmap.height()} • {size_text}")
            
        except Exception as e:
            self.logo_label.clear()
            self.logo_label.setText("❌ Error displaying logo")
            self.logo_label.setStyleSheet("""
                QLabel {
                    border: 2px dashed #f44336;
                    border-radius: 10px;
                    background-color: #ffebee;
                    min-height: 300px;
                    color: #f44336;
                    font-size: 14px;
                }
            """)
            self.logo_info_label.setText(f"Display error: {str(e)}")


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("PDF Information Extractor")
    app.setApplicationVersion("1.0.0")
    
    # Create and show main window
    window = PDFExtractorUI()
    window.show()
    
    # Run application
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

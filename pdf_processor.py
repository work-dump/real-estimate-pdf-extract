import PyPDF2
import pdfplumber
import os
from PIL import Image
import io
from pathlib import Path


class PDFProcessor:
    def __init__(self):
        self.res_folder = Path("res")
        self.res_folder.mkdir(exist_ok=True)
    
    def extract_text_and_logo(self, pdf_path):
        """
        Extract text content and first image (logo) from PDF using multiple methods
        
        Args:
            pdf_path (str): Path to the PDF file
            
        Returns:
            tuple: (extracted_text, logo_saved_path)
        """
        try:
            # Use comprehensive text extraction combining multiple methods
            text_content = self._extract_text_comprehensive(pdf_path)
            
            # Extract first image (logo) using pypdf
            logo_path = self._extract_first_image(pdf_path)
            
            return text_content, logo_path
            
        except Exception as e:
            raise Exception(f"Error processing PDF: {str(e)}")
    
    def _extract_text_pdfplumber(self, pdf_path):
        """Extract text using pdfplumber"""
        text_content = ""
        
        with pdfplumber.open(pdf_path) as pdf:
            # Extract text from ALL pages to ensure complete coverage
            max_pages = len(pdf.pages)  # Process all pages, not just first 3
            for i in range(max_pages):
                page = pdf.pages[i]
                page_text = page.extract_text()
                if page_text:
                    text_content += page_text + "\n\n"
        
        return text_content.strip()
    
    def _extract_text_comprehensive(self, pdf_path):
        """
        Comprehensive text extraction using multiple methods for maximum coverage
        """
        all_text = []
        
        # Method 1: pdfplumber (good for structured text and tables)
        try:
            pdfplumber_text = self._extract_text_pdfplumber(pdf_path)
            if pdfplumber_text:
                all_text.append(("pdfplumber", pdfplumber_text))
        except Exception as e:
            print(f"pdfplumber extraction failed: {e}")
        
        # Method 2: PyPDF2 (good for different text encodings and comprehensive extraction)
        try:
            pypdf2_text = self._extract_text_pypdf2(pdf_path)
            if pypdf2_text:
                all_text.append(("PyPDF2", pypdf2_text))
        except Exception as e:
            print(f"PyPDF2 extraction failed: {e}")
            
        # Method 3: PyPDF2 with page-by-page extraction
        try:
            pypdf2_detailed_text = self._extract_text_pypdf2_detailed(pdf_path)
            if pypdf2_detailed_text:
                all_text.append(("PyPDF2_detailed", pypdf2_detailed_text))
        except Exception as e:
            print(f"PyPDF2 detailed extraction failed: {e}")
        
        # Method 4: Enhanced pdfplumber with different settings
        try:
            enhanced_text = self._extract_text_enhanced_pdfplumber(pdf_path)
            if enhanced_text:
                all_text.append(("enhanced_pdfplumber", enhanced_text))
        except Exception as e:
            print(f"Enhanced pdfplumber extraction failed: {e}")
        
        # Method 5: Financial data extraction (tables, prices, structured data)
        try:
            financial_text = self._extract_financial_data(pdf_path)
            if financial_text:
                all_text.append(("financial_data", financial_text))
        except Exception as e:
            print(f"Financial data extraction failed: {e}")
        
        if not all_text:
            return "No text could be extracted from the PDF."
        
        # Combine and deduplicate text from different methods
        return self._combine_extracted_text(all_text)
    
    def _extract_text_pypdf2(self, pdf_path):
        """Extract text using PyPDF2 - comprehensive extraction"""
        text_content = ""
        
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                # Extract text from ALL pages
                max_pages = len(reader.pages)
                
                for i in range(max_pages):
                    page = reader.pages[i]
                    page_text = page.extract_text()
                    if page_text:
                        text_content += page_text + "\n\n"
        except Exception as e:
            print(f"PyPDF2 text extraction error: {e}")
        
        return text_content.strip()
    
    def _extract_text_pypdf2_detailed(self, pdf_path):
        """Detailed PyPDF2 extraction with additional processing"""
        text_content = ""
        
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                # Extract text from ALL pages with detailed processing
                max_pages = len(reader.pages)
                
                for i in range(max_pages):
                    page = reader.pages[i]
                    
                    # Try multiple extraction approaches
                    page_texts = []
                    
                    # Standard extraction
                    try:
                        standard_text = page.extract_text()
                        if standard_text:
                            page_texts.append(standard_text)
                    except Exception:
                        pass
                    
                    # Try extracting with different parameters if available
                    try:
                        # Some versions of PyPDF2 support extraction_mode parameter
                        if hasattr(page, 'extract_text'):
                            alt_text = page.extract_text()
                            if alt_text and alt_text not in page_texts:
                                page_texts.append(alt_text)
                    except Exception:
                        pass
                    
                    # Process page content objects directly
                    try:
                        content_text = self._extract_from_content_stream(page)
                        if content_text and content_text not in page_texts:
                            page_texts.append(content_text)
                    except Exception:
                        pass
                    
                    # Combine all extracted text for this page
                    if page_texts:
                        # Use the longest text as it's likely most complete
                        best_text = max(page_texts, key=len)
                        text_content += best_text + "\n\n"
                        
        except Exception as e:
            print(f"PyPDF2 detailed extraction error: {e}")
        
        return text_content.strip()
    
    def _extract_from_content_stream(self, page):
        """Extract text directly from PDF content stream"""
        try:
            # Access the page's content stream
            if '/Contents' in page:
                contents = page['/Contents']
                if hasattr(contents, 'get_object'):
                    content_obj = contents.get_object()
                    if hasattr(content_obj, 'get_data'):
                        # This is a simplified approach - actual content stream parsing is complex
                        content_data = content_obj.get_data()
                        # Basic text extraction from content stream
                        # This is a simplified implementation
                        return ""  # Would need more complex parsing for full implementation
            return ""
        except Exception:
            return ""
    
    def _extract_text_enhanced_pdfplumber(self, pdf_path):
        """Enhanced pdfplumber extraction with different settings"""
        text_content = ""
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                max_pages = len(pdf.pages)  # Process ALL pages
                
                for i in range(max_pages):
                    page = pdf.pages[i]
                    
                    # Try different extraction methods
                    methods_to_try = [
                        # Standard extraction
                        lambda p: p.extract_text(),
                        # With layout preservation
                        lambda p: p.extract_text(layout=True),
                        # Character-by-character extraction
                        lambda p: self._extract_chars_to_text(p),
                        # Table extraction as text
                        lambda p: self._extract_tables_as_text(p)
                    ]
                    
                    page_texts = []
                    for method in methods_to_try:
                        try:
                            result = method(page)
                            if result and result.strip():
                                page_texts.append(result.strip())
                        except Exception:
                            continue
                    
                    # Combine page texts
                    if page_texts:
                        # Use the longest text as it's likely most complete
                        best_text = max(page_texts, key=len)
                        text_content += best_text + "\n\n"
        
        except Exception as e:
            print(f"Enhanced pdfplumber extraction error: {e}")
        
        return text_content.strip()
    
    def _extract_chars_to_text(self, page):
        """Extract text character by character for maximum coverage"""
        try:
            chars = page.chars
            if not chars:
                return ""
            
            # Sort characters by position (top to bottom, left to right)
            chars_sorted = sorted(chars, key=lambda x: (x['top'], x['x0']))
            
            # Group characters into lines and words
            lines = []
            current_line = []
            current_y = None
            tolerance = 2  # Pixel tolerance for same line
            
            for char in chars_sorted:
                if current_y is None or abs(char['top'] - current_y) <= tolerance:
                    current_line.append(char['text'])
                    current_y = char['top']
                else:
                    if current_line:
                        lines.append(''.join(current_line))
                    current_line = [char['text']]
                    current_y = char['top']
            
            # Add the last line
            if current_line:
                lines.append(''.join(current_line))
            
            return '\n'.join(lines)
        
        except Exception:
            return ""
    
    def _extract_tables_as_text(self, page):
        """Extract tables and convert to text"""
        try:
            tables = page.extract_tables()
            if not tables:
                return ""
            
            table_texts = []
            for table in tables:
                if table:
                    # Convert table to text
                    table_text = []
                    for row in table:
                        if row:
                            row_text = ' | '.join([str(cell) if cell else '' for cell in row])
                            table_text.append(row_text)
                    
                    if table_text:
                        table_texts.append('\n'.join(table_text))
            
            return '\n\n'.join(table_texts)
        
        except Exception:
            return ""
    
    def _combine_extracted_text(self, text_sources):
        """
        Intelligently combine text from different extraction methods
        """
        if not text_sources:
            return ""
        
        if len(text_sources) == 1:
            return text_sources[0][1]
        
        # Find the method that extracted the most text
        best_method = max(text_sources, key=lambda x: len(x[1]))
        primary_text = best_method[1]
        
        # Look for additional unique content in other methods
        all_unique_lines = set()
        method_lines = {}
        
        for method_name, text in text_sources:
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            method_lines[method_name] = lines
            all_unique_lines.update(lines)
        
        # Use primary text as base and add missing important lines
        primary_lines = set(method_lines[best_method[0]])
        
        additional_lines = []
        for line in all_unique_lines:
            if line not in primary_lines and len(line) > 10:  # Only add substantial lines
                # Check if this line adds meaningful content
                if any(keyword in line.lower() for keyword in [
                    'price', 'address', 'tenant', 'agent', 'contact', 'phone', 'email',
                    'property', 'square', 'feet', 'sf', '$', '@', 'street', 'avenue', 'road'
                ]):
                    additional_lines.append(line)
        
        # Combine primary text with additional unique content
        if additional_lines:
            combined_text = primary_text + "\n\n" + "\n".join(additional_lines)
            return combined_text
        
        return primary_text
    
    def _extract_financial_data(self, pdf_path):
        """
        Specialized extraction for financial data, tables, and structured content
        """
        financial_content = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_financial_data = []
                    
                    # Extract all tables from the page
                    tables = page.extract_tables()
                    if tables:
                        print(f"📊 Found {len(tables)} tables on page {page_num + 1}")
                        for table_idx, table in enumerate(tables):
                            if table:
                                table_text = f"\n=== TABLE {table_idx + 1} ON PAGE {page_num + 1} ===\n"
                                for row in table:
                                    if row:
                                        # Clean and join row data
                                        clean_row = [str(cell).strip() if cell else '' for cell in row]
                                        table_text += ' | '.join(clean_row) + '\n'
                                table_text += "=== END TABLE ===\n"
                                page_financial_data.append(table_text)
                    
                    # Look for price-related text patterns
                    page_text = page.extract_text()
                    if page_text:
                        lines = page_text.split('\n')
                        financial_lines = []
                        
                        # Look for lines with financial keywords
                        financial_keywords = [
                            'price', 'cost', 'rent', 'cap rate', 'annual', '$', 
                            'financing', 'lease', 'square', 'feet', 'sf', 'acres',
                            'year', 'option', 'return', 'income', 'revenue'
                        ]
                        
                        for line in lines:
                            line_lower = line.lower().strip()
                            if line_lower and any(keyword in line_lower for keyword in financial_keywords):
                                financial_lines.append(line.strip())
                        
                        if financial_lines:
                            financial_text = f"\n=== FINANCIAL DATA FROM PAGE {page_num + 1} ===\n"
                            financial_text += '\n'.join(financial_lines)
                            financial_text += f"\n=== END PAGE {page_num + 1} FINANCIAL DATA ===\n"
                            page_financial_data.append(financial_text)
                    
                    # Look for structured data using character positions
                    chars = page.chars
                    if chars:
                        # Group characters by y-position to find structured layouts
                        y_groups = {}
                        for char in chars:
                            y_pos = round(char['top'])
                            if y_pos not in y_groups:
                                y_groups[y_pos] = []
                            y_groups[y_pos].append(char)
                        
                        # Look for lines that might contain financial data
                        structured_lines = []
                        for y_pos in sorted(y_groups.keys()):
                            line_chars = sorted(y_groups[y_pos], key=lambda x: x['x0'])
                            line_text = ''.join([char['text'] for char in line_chars]).strip()
                            
                            if line_text and ('$' in line_text or any(keyword in line_text.lower() for keyword in ['price', 'rent', 'cap', 'rate', 'year'])):
                                structured_lines.append(line_text)
                        
                        if structured_lines:
                            structured_text = f"\n=== STRUCTURED DATA FROM PAGE {page_num + 1} ===\n"
                            structured_text += '\n'.join(structured_lines)
                            structured_text += f"\n=== END PAGE {page_num + 1} STRUCTURED DATA ===\n"
                            page_financial_data.append(structured_text)
                    
                    # Add all page financial data
                    financial_content.extend(page_financial_data)
            
            return '\n'.join(financial_content) if financial_content else ""
            
        except Exception as e:
            print(f"Error in financial data extraction: {e}")
            return ""
    
    def _extract_first_image(self, pdf_path):
        """Extract the first image from PDF (assumed to be the logo)"""
        pdf_filename = Path(pdf_path).stem
        logo_folder = self.res_folder / pdf_filename
        logo_folder.mkdir(exist_ok=True)
        
        try:
            # Open PDF with PyPDF2
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                # Look for images in the first few pages
                for page_num in range(min(3, len(reader.pages))):
                    page = reader.pages[page_num]
                    
                    # Check if page has resources and XObjects (images)
                    try:
                        if '/Resources' in page and '/XObject' in page['/Resources']:
                            xObject = page['/Resources']['/XObject']
                            
                            # Handle both direct objects and indirect references
                            if hasattr(xObject, 'get_object'):
                                xObject = xObject.get_object()
                            
                            for obj_name in xObject:
                                obj = xObject[obj_name]
                                
                                # Handle indirect references
                                if hasattr(obj, 'get_object'):
                                    obj = obj.get_object()
                                
                                # Check if it's an image
                                if obj.get('/Subtype') == '/Image':
                                    try:
                                        # Extract image data
                                        width = obj['/Width']
                                        height = obj['/Height']
                                        
                                        # Get image data
                                        if hasattr(obj, '_data'):
                                            data = obj._data
                                        elif hasattr(obj, 'get_data'):
                                            data = obj.get_data()
                                        else:
                                            continue
                                        
                                        # Determine file extension based on filter
                                        if '/Filter' in obj:
                                            filter_type = obj['/Filter']
                                            if filter_type == '/DCTDecode':
                                                # JPEG
                                                logo_filename = "logo.jpg"
                                                logo_path = logo_folder / logo_filename
                                                with open(logo_path, "wb") as img_file:
                                                    img_file.write(data)
                                                print(f"✅ Logo extracted as JPEG: {logo_path}")
                                                return str(logo_path)
                                            elif filter_type == '/FlateDecode':
                                                # PNG or other compressed format
                                                logo_filename = "logo.png"
                                                logo_path = logo_folder / logo_filename
                                                try:
                                                    # Try to create PIL image
                                                    mode = "RGB" if obj.get('/ColorSpace') == '/DeviceRGB' else "P"
                                                    img = Image.frombytes(mode, (width, height), data)
                                                    img.save(logo_path)
                                                    print(f"✅ Logo extracted as PNG: {logo_path}")
                                                    return str(logo_path)
                                                except Exception:
                                                    # Fallback: save raw data
                                                    with open(logo_path, "wb") as img_file:
                                                        img_file.write(data)
                                                    print(f"✅ Logo extracted as raw PNG: {logo_path}")
                                                    return str(logo_path)
                                        else:
                                            # No filter, try to save as raw image
                                            logo_filename = "logo.png"
                                            logo_path = logo_folder / logo_filename
                                            with open(logo_path, "wb") as img_file:
                                                img_file.write(data)
                                            print(f"✅ Logo extracted as raw image: {logo_path}")
                                            return str(logo_path)
                                            
                                    except Exception as img_error:
                                        print(f"❌ Error extracting image {obj_name}: {img_error}")
                                        continue
                    except Exception as page_error:
                        print(f"❌ Error processing page {page_num}: {page_error}")
                        continue
            
            # If no images found with standard method, try alternative approach
            print("⚠️ No images found with standard extraction, trying alternative method...")
            return self._extract_image_alternative(pdf_path, logo_folder)
            
        except Exception as e:
            print(f"❌ PyPDF2 image extraction failed: {e}")
            # Try alternative extraction method
            return self._extract_image_alternative(pdf_path, logo_folder)
    
    def _extract_image_alternative(self, pdf_path, logo_folder):
        """Alternative image extraction method using PyMuPDF for robust image extraction"""
        try:
            # Try using PyMuPDF for better image extraction
            import fitz  # PyMuPDF
            
            doc = fitz.open(pdf_path)
            
            # Look for images in the first few pages
            for page_num in range(min(3, len(doc))):
                page = doc[page_num]
                image_list = page.get_images()
                
                if image_list:
                    print(f"📸 Found {len(image_list)} images on page {page_num + 1} with PyMuPDF")
                    
                    # Get the first image
                    img_index = image_list[0][0]  # First image's xref
                    base_image = doc.extract_image(img_index)
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    
                    # Save the image
                    logo_filename = f"logo.{image_ext}"
                    logo_path = logo_folder / logo_filename
                    
                    with open(logo_path, "wb") as img_file:
                        img_file.write(image_bytes)
                    
                    doc.close()
                    print(f"✅ Logo extracted successfully with PyMuPDF: {logo_path}")
                    return str(logo_path)
            
            doc.close()
            
            # If PyMuPDF didn't work, try pdfplumber detection
            print("⚠️ PyMuPDF found no images, trying pdfplumber detection...")
            return self._extract_image_pdfplumber_fallback(pdf_path, logo_folder)
            
        except Exception as e:
            print(f"❌ PyMuPDF image extraction failed: {e}")
            # Try pdfplumber as final fallback
            return self._extract_image_pdfplumber_fallback(pdf_path, logo_folder)
    
    def _extract_image_pdfplumber_fallback(self, pdf_path, logo_folder):
        """Final fallback using pdfplumber for image detection"""
        try:
            import pdfplumber
            
            with pdfplumber.open(pdf_path) as pdf:
                for page_num in range(min(3, len(pdf.pages))):
                    page = pdf.pages[page_num]
                    
                    # Try to get images from pdfplumber
                    if hasattr(page, 'images') and page.images:
                        print(f"📸 pdfplumber detected {len(page.images)} images on page {page_num + 1}")
                        
                        # Create a detection file
                        logo_filename = "logo_detected.txt"
                        logo_path = logo_folder / logo_filename
                        
                        with open(logo_path, "w") as f:
                            f.write(f"Image detected on page {page_num + 1}\n")
                            f.write(f"Image count: {len(page.images)}\n")
                            f.write("Note: Actual image extraction requires enhanced methods\n")
                        
                        print(f"📝 Image detected, info saved: {logo_path}")
                        return str(logo_path)
            
            print("❌ No images found with any method")
            return None
            
        except Exception as e:
            print(f"❌ pdfplumber fallback failed: {e}")
            return None
    
    def get_pdf_info(self, pdf_path):
        """Get basic PDF information"""
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                info = {
                    "pages": len(reader.pages),
                    "title": reader.metadata.get("/Title", "") if reader.metadata else "",
                    "author": reader.metadata.get("/Author", "") if reader.metadata else "",
                    "subject": reader.metadata.get("/Subject", "") if reader.metadata else ""
                }
            return info
        except Exception as e:
            return {"error": str(e)}

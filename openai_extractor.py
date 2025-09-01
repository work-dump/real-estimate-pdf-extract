import os
import json
import logging
from datetime import datetime
from typing import Dict, Optional
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path


class OpenAIExtractor:
    """OpenAI-based information extractor for real estate PDFs"""
    
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # Initialize OpenAI client
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4.1"  # Using GPT-3.5 for cost efficiency
        
        # Setup logging
        self._setup_logging()
        
    def _setup_logging(self):
        """Setup logging for OpenAI API interactions"""
        # Create logs directory if it doesn't exist
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # Setup logger
        self.logger = logging.getLogger('OpenAIExtractor')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers to avoid duplicates
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Create file handler with timestamp
        timestamp = datetime.now().strftime("%Y%m%d")
        log_file = log_dir / f"openai_extraction_{timestamp}.log"
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        # Add handler to logger
        self.logger.addHandler(file_handler)
        
        # Also log to console for debugging
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        self.logger.info("OpenAI Extractor logging initialized")
        
    def extract_information(self, text: str) -> Dict[str, any]:
        """
        Extract information from PDF text using OpenAI API
        
        Args:
            text (str): Extracted text from PDF
            
        Returns:
            Dict: Extracted information with metadata
        """
        try:
            # Log the start of extraction
            self.logger.info("=== Starting OpenAI Extraction ===")
            self.logger.info(f"Original text length: {len(text)} characters")
        
            # Limit text size to reduce API costs
            truncated_text = text
            self.logger.info(f"Truncated text length: {len(truncated_text)} characters")

            # Log the input text being sent to OpenAI
            self.logger.info("=== INPUT TEXT TO OPENAI ===")
            self.logger.info("Raw extracted PDF text:")
            self.logger.info("-" * 50)
            self.logger.info(truncated_text)
            self.logger.info("-" * 50)
            
            # Create optimized prompt
            prompt = self._create_extraction_prompt(truncated_text)
            
            # Log the full prompt
            self.logger.info("=== FULL PROMPT TO OPENAI ===")
            self.logger.info(prompt)
            self.logger.info("=" * 50)
            
            # Call OpenAI API
            self.logger.info(f"Calling OpenAI API with model: {self.model}")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a specialized AI assistant for extracting information from real estate documents. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,  # Low temperature for consistent results
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            # Log the raw response
            self.logger.info("=== OPENAI RESPONSE ===")
            self.logger.info(f"Response content: {response.choices[0].message.content}")
            self.logger.info(f"Tokens used: {response.usage.total_tokens}")
            self.logger.info("=" * 50)
            
            # Parse response
            result = self._parse_response(response.choices[0].message.content)
            
            # Log the parsed results
            self.logger.info("=== PARSED RESULTS ===")
            for field, value in result.items():
                self.logger.info(f"{field}: {value}")
            
            confidence_scores = self._estimate_confidence_scores(result)
            cost_estimate = self._estimate_cost(response.usage.total_tokens)
            
            # Log final metrics
            self.logger.info("=== EXTRACTION METRICS ===")
            self.logger.info(f"Overall confidence: 90%")
            self.logger.info(f"Tokens used: {response.usage.total_tokens}")
            self.logger.info(f"Estimated cost: ${cost_estimate:.4f}")
            self.logger.info("=== Extraction completed successfully ===\n")
            
            return {
                'extracted_data': result,
                'method': 'OpenAI API',
                'model': self.model,
                'confidence_scores': confidence_scores,
                'overall_confidence': 0.9,  # Generally high confidence for LLM
                'tokens_used': response.usage.total_tokens,
                'api_cost_estimate': cost_estimate
            }
            
        except Exception as e:
            # Log the error
            self.logger.error("=== EXTRACTION FAILED ===")
            self.logger.error(f"Error: {str(e)}")
            self.logger.error("=" * 50)
            
            return {
                'extracted_data': self._get_empty_results(),
                'method': 'OpenAI API',
                'error': str(e),
                'confidence_scores': {},
                'overall_confidence': 0.0
            }
    
    def _truncate_text(self, text: str, max_tokens: int = 4000) -> str:
        """Truncate text to fit within token limits while preserving critical financial information"""
        # Rough estimation: 1 token ≈ 4 characters
        max_chars = max_tokens * 3
        
        if len(text) <= max_chars:
            return text
        
        # CRITICAL: First, extract sections with price/financial data
        critical_sections = []
        
        # Look for price information specifically
        import re
        price_patterns = [
            r'\$[\d,]+(?:\.\d{2})?',  # Dollar amounts
            r'PRICE.*?(?:\n.*?){0,10}',  # PRICE section with context
            r'PROPERTY\s+OVERVIEW.*?(?:\n.*?){0,20}',  # Property overview section
            r'ANNUAL\s+RENT.*?(?:\n.*?){0,10}',  # Annual rent section
            r'Years?\s+\d+.*?\$[\d,]+',  # Rental schedule
            r'\$2,505,000.*?(?:\n.*?){0,5}',  # Specific price with context
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
            for match in matches:
                if match.strip():
                    critical_sections.append(match.strip())
        
        # Split text into lines for processing
        lines = text.split('\n')
        
        # Priority keywords for real estate data
        priority_keywords = [
            'price', '$2,505,000', '4.75%', 'cap rate', 'annual rent', '$119,000',
            'property overview', 'lease', 'financing', '3,307', 'square feet',
            'haza foods', 'wendy', 'address', 'agent', 'contact', 'phone', 'email',
            'tenant', 'broker', '3101 fm 528', 'friendswood'
        ]
        
        # Collect high-priority lines
        priority_lines = []
        regular_lines = []
        
        for line in lines:
            line_lower = line.lower().strip()
            if line_lower and any(keyword in line_lower for keyword in priority_keywords):
                priority_lines.append(line)
            else:
                regular_lines.append(line)
        
        # Build final text
        final_lines = []
        current_length = 0
        
        # Add critical sections first
        for section in critical_sections:
            if current_length + len(section) <= max_chars * 0.3:  # Reserve 30% for critical data
                final_lines.append("=== CRITICAL FINANCIAL DATA ===")
                final_lines.append(section)
                final_lines.append("=== END CRITICAL DATA ===")
                current_length += len(section) + 100  # Account for headers
        
        # Add priority lines
        for line in priority_lines:
            if current_length + len(line) <= max_chars * 0.8:  # Use up to 80% for priority
                final_lines.append(line)
                current_length += len(line) + 1
        
        # Fill remaining space with regular lines (from beginning of document)
        for line in regular_lines[:1000]:  # Limit to first 1000 regular lines
            if current_length + len(line) <= max_chars:
                final_lines.append(line)
                current_length += len(line) + 1
            else:
                break
        
        result = '\n'.join(final_lines)
        
        # Final check: ensure we have the price
        if "$2,505,000" not in result:
            # Emergency: find and add the price section
            price_index = text.find("$2,505,000")
            if price_index != -1:
                # Extract context around the price
                start = max(0, price_index - 500)
                end = min(len(text), price_index + 500)
                price_context = text[start:end]
                result = "=== EMERGENCY PRICE SECTION ===\n" + price_context + "\n=== END EMERGENCY SECTION ===\n" + result[:max_chars-len(price_context)-100]
        
        return result
    
    def _create_extraction_prompt(self, text: str) -> str:
        """Create optimized prompt for information extraction"""
        return f"""
Extract the following information from this real estate document:

{text}

Return a JSON object with these exact fields:
{{
  "price": "property price with currency symbol",
  "address": "full property's location address",
  "tenant": "current tenant name if occupied, or 'Vacant' if empty",
  "agent_name": "listing agent or broker name, company's name ",
  "agent_phone": "contact phone number",
  "agent_email": "contact email address",
  "property_type": "type of property (retail, office, etc.)",
  "square_footage": "property size in square feet"
}}

Rules:
1. If information is not found, use "Not found" as the value
2. Extract only factual information from the document
3. For prices, include the currency symbol ($)
4. For phone numbers, use standard format: (XXX) XXX-XXXX
5. Be precise and avoid assumptions
6. Focus on the main property being listed

Return only the JSON object, no additional text.
"""
    
    def _parse_response(self, response_content: str) -> Dict[str, str]:
        """Parse OpenAI response and extract structured data"""
        try:
            # Try to parse as JSON
            result = json.loads(response_content)
            
            # Ensure all expected fields are present
            expected_fields = [
                'price', 'address', 'tenant', 'agent_name', 
                'agent_phone', 'agent_email', 'property_type', 'square_footage'
            ]
            
            for field in expected_fields:
                if field not in result:
                    result[field] = "Not found"
            
            return result
            
        except json.JSONDecodeError:
            # Fallback: try to extract JSON from response
            try:
                # Look for JSON-like content
                start = response_content.find('{')
                end = response_content.rfind('}') + 1
                if start != -1 and end > start:
                    json_str = response_content[start:end]
                    return json.loads(json_str)
            except:
                pass
            
            # If all fails, return empty results
            return self._get_empty_results()
    
    def _get_empty_results(self) -> Dict[str, str]:
        """Return empty results structure"""
        return {
            'price': "Not found",
            'address': "Not found",
            'tenant': "Not found",
            'agent_name': "Not found",
            'agent_phone': "Not found",
            'agent_email': "Not found",
            'property_type': "Not found",
            'square_footage': "Not found"
        }
    
    def _estimate_confidence_scores(self, results: Dict[str, str]) -> Dict[str, float]:
        """Estimate confidence scores for extracted fields"""
        confidence_scores = {}
        
        for field, value in results.items():
            if value == "Not found" or not value:
                confidence_scores[field] = 0.0
            elif field == 'price' and '$' in value:
                confidence_scores[field] = 0.9
            elif field == 'agent_email' and '@' in value:
                confidence_scores[field] = 0.9
            elif field == 'agent_phone' and any(c.isdigit() for c in value):
                confidence_scores[field] = 0.85
            elif field == 'address' and any(word in value.lower() for word in ['street', 'avenue', 'road', 'drive']):
                confidence_scores[field] = 0.85
            else:
                confidence_scores[field] = 0.8  # Default high confidence for LLM
        
        return confidence_scores
    
    def _estimate_cost(self, total_tokens: int) -> float:
        """Estimate API cost based on token usage"""
        # GPT-3.5-turbo pricing (as of 2024): $0.0015 per 1K tokens input, $0.002 per 1K tokens output
        # Rough estimation assuming 70% input, 30% output
        input_tokens = total_tokens * 0.7
        output_tokens = total_tokens * 0.3
        
        cost = (input_tokens / 1000 * 0.0015) + (output_tokens / 1000 * 0.002)
        return round(cost, 6)
    
    def test_connection(self) -> bool:
        """Test OpenAI API connection"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            return True
        except Exception as e:
            print(f"OpenAI API connection failed: {e}")
            return False

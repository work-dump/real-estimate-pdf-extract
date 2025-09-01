import re
import json
from typing import Dict, List, Optional
from collections import Counter
import string


class NERExtractor:
    """Enhanced NER-based information extractor for real estate PDFs"""
    
    def __init__(self):
        # Common real estate terms and patterns
        self.business_keywords = [
            'restaurant', 'retail', 'store', 'shop', 'cafe', 'coffee', 'pizza', 
            'burger', 'food', 'pharmacy', 'bank', 'office', 'medical', 'dental',
            'fitness', 'gym', 'salon', 'spa', 'hotel', 'motel', 'gas station',
            'convenience', 'grocery', 'market', 'auto', 'repair', 'service'
        ]
        
        self.agent_titles = [
            'agent', 'broker', 'realtor', 'representative', 'advisor', 'consultant',
            'specialist', 'manager', 'director', 'associate', 'partner'
        ]
        
        self.property_indicators = [
            'property', 'building', 'space', 'suite', 'unit', 'floor', 'square feet',
            'sf', 'sq ft', 'acres', 'lot', 'parcel', 'site', 'location'
        ]
        
        self.extraction_patterns = {
            'price': [
                r'\$[\d,]+(?:\.\d{2})?',  # $1,250,000.00
                r'(?:Price|Sale Price|List Price|Asking Price):\s*\$?([\d,]+(?:\.\d{2})?)',
                r'USD\s*([\d,]+)',
                r'\$\s*([\d,]+(?:\.\d{2})?)',
                r'(?:Rent|Monthly Rent):\s*\$?([\d,]+(?:\.\d{2})?)',
            ],
            'address': [
                r'\d+\s+[A-Za-z\s]+(?:Street|St\.?|Avenue|Ave\.?|Road|Rd\.?|Drive|Dr\.?|Lane|Ln\.?|Boulevard|Blvd\.?|Way|Place|Pl\.?|Court|Ct\.?)',
                r'\d+\s+[A-Za-z\s\-\']+,\s*[A-Za-z\s]+,\s*[A-Z]{2}\s*\d{5}(?:-\d{4})?',
                r'(?:Address|Property Address|Location):\s*([^\n]+)',
                r'\d+\s+[A-Za-z0-9\s\-\'\.]+(?:,\s*[A-Za-z\s]+){1,2}',
            ],
            'tenant': [
                r'(?:Tenant|Current Tenant|Occupied by|Leased to|Lessee):\s*([A-Za-z\s&,.\-\']+?)(?:\n|$|,\s*(?:Phone|Email|Contact))',
                r'(?:Tenant|Occupied by):\s*([A-Za-z\s&,.\-\']+)',
                r'(?:Business|Store|Restaurant):\s*([A-Za-z\s&,.\-\']+)',
            ],
            'agent_name': [
                r'(?:Agent|Listing Agent|Broker|Representative|Contact):\s*([A-Za-z\s\.\-\']+?)(?:\n|Phone|Email|$)',
                r'(?:Listed by|Presented by):\s*([A-Za-z\s\.\-\']+)',
                r'(?:For more information contact):\s*([A-Za-z\s\.\-\']+)',
            ],
            'agent_phone': [
                r'(?:Phone|Tel|Cell|Mobile):\s*([\d\-\(\)\s\.]+)',
                r'\b(\d{3}[-.\s]?\d{3}[-.\s]?\d{4})\b',
                r'\((\d{3})\)\s*(\d{3})[-.\s]?(\d{4})',
            ],
            'agent_email': [
                r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
                r'(?:Email|E-mail):\s*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            ],
            'property_type': [
                r'(?:Property Type|Type):\s*([A-Za-z\s\-]+?)(?:\n|$)',
                r'(?:Building Type|Use):\s*([A-Za-z\s\-]+)',
                r'\b(Retail|Restaurant|Office|Warehouse|Industrial|Commercial|Mixed Use)\b',
            ],
            'square_footage': [
                r'([\d,]+)\s*(?:sq\.?\s*ft\.?|square feet|SF)',
                r'(?:Size|Square Footage|Area):\s*([\d,]+)\s*(?:sq\.?\s*ft\.?|SF)',
            ]
        }
    
    def extract_information(self, text: str) -> Dict[str, any]:
        """
        Extract information from PDF text using regex patterns
        
        Args:
            text (str): Extracted text from PDF
            
        Returns:
            Dict: Extracted information with confidence scores
        """
        results = {}
        confidence_scores = {}
        
        for field, patterns in self.extraction_patterns.items():
            extracted_value, confidence = self._extract_field(text, patterns, field)
            results[field] = extracted_value
            confidence_scores[field] = confidence
        
        # Post-process results
        results = self._post_process_results(results)
        
        # Apply intelligent NER enhancements
        enhanced_results = self._apply_intelligent_ner(text, results)
        
        # Recalculate confidence scores for enhanced results
        final_confidence_scores = self._calculate_enhanced_confidence(enhanced_results, confidence_scores)
        
        return {
            'extracted_data': enhanced_results,
            'confidence_scores': final_confidence_scores,
            'method': 'Enhanced NER with AI Logic',
            'overall_confidence': sum(final_confidence_scores.values()) / len(final_confidence_scores)
        }
    
    def _extract_field(self, text: str, patterns: List[str], field_name: str) -> tuple:
        """Extract a specific field using multiple patterns"""
        matches = []
        
        for pattern in patterns:
            found_matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
            if found_matches:
                # Handle tuple results from groups
                if isinstance(found_matches[0], tuple):
                    matches.extend([''.join(match) for match in found_matches])
                else:
                    matches.extend(found_matches)
        
        if not matches:
            return None, 0.0
        
        # Get the best match based on field-specific logic
        best_match = self._select_best_match(matches, field_name)
        confidence = self._calculate_confidence(best_match, field_name, len(matches))
        
        return best_match, confidence
    
    def _select_best_match(self, matches: List[str], field_name: str) -> str:
        """Select the best match from multiple candidates"""
        if not matches:
            return None
        
        # Remove duplicates while preserving order
        unique_matches = []
        seen = set()
        for match in matches:
            cleaned_match = match.strip()
            if cleaned_match and cleaned_match.lower() not in seen:
                unique_matches.append(cleaned_match)
                seen.add(cleaned_match.lower())
        
        if not unique_matches:
            return None
        
        # Field-specific selection logic
        if field_name == 'price':
            # Prefer longer price strings (more likely to be complete)
            return max(unique_matches, key=len)
        elif field_name == 'address':
            # Prefer addresses with more components (city, state)
            return max(unique_matches, key=lambda x: x.count(','))
        elif field_name in ['agent_phone']:
            # Prefer phone numbers with proper formatting
            formatted_phones = [m for m in unique_matches if '(' in m or '-' in m]
            return formatted_phones[0] if formatted_phones else unique_matches[0]
        else:
            # For other fields, prefer the first match (usually most relevant)
            return unique_matches[0]
    
    def _calculate_confidence(self, match: str, field_name: str, match_count: int) -> float:
        """Calculate confidence score for extracted field"""
        if not match:
            return 0.0
        
        base_confidence = 0.6  # Base confidence for finding a match
        
        # Boost confidence based on field-specific validation
        if field_name == 'price' and '$' in match and any(c.isdigit() for c in match):
            base_confidence += 0.3
        elif field_name == 'agent_email' and '@' in match and '.' in match:
            base_confidence += 0.3
        elif field_name == 'agent_phone' and len(re.findall(r'\d', match)) >= 10:
            base_confidence += 0.3
        elif field_name == 'address' and any(word in match.lower() for word in ['street', 'avenue', 'road', 'drive', 'lane']):
            base_confidence += 0.2
        
        # Multiple matches can indicate higher confidence
        if match_count > 1:
            base_confidence += min(0.1 * (match_count - 1), 0.2)
        
        return min(base_confidence, 1.0)
    
    def _post_process_results(self, results: Dict[str, str]) -> Dict[str, str]:
        """Clean and format extracted results"""
        processed = {}
        
        for field, value in results.items():
            if value is None:
                processed[field] = "Not found"
            elif field == 'price':
                # Clean price formatting
                processed[field] = self._clean_price(value)
            elif field in ['agent_name', 'tenant']:
                # Clean names
                processed[field] = self._clean_name(value)
            elif field == 'agent_phone':
                # Format phone number
                processed[field] = self._format_phone(value)
            else:
                processed[field] = value.strip() if isinstance(value, str) else str(value)
        
        return processed
    
    def _clean_price(self, price_str: str) -> str:
        """Clean and format price string"""
        if not price_str:
            return "Not found"
        
        # Remove extra whitespace and ensure $ prefix
        cleaned = re.sub(r'\s+', ' ', price_str.strip())
        if not cleaned.startswith('$'):
            cleaned = '$' + cleaned
        
        return cleaned
    
    def _clean_name(self, name_str: str) -> str:
        """Clean name strings"""
        if not name_str:
            return "Not found"
        
        # Remove extra whitespace and title case
        cleaned = re.sub(r'\s+', ' ', name_str.strip())
        return cleaned.title()
    
    def _format_phone(self, phone_str: str) -> str:
        """Format phone number"""
        if not phone_str:
            return "Not found"
        
        # Extract digits only
        digits = re.findall(r'\d', phone_str)
        if len(digits) >= 10:
            # Format as (XXX) XXX-XXXX
            return f"({''.join(digits[:3])}) {''.join(digits[3:6])}-{''.join(digits[6:10])}"
        
        return phone_str
    
    def _apply_intelligent_ner(self, text: str, basic_results: Dict[str, str]) -> Dict[str, str]:
        """Apply intelligent NER logic to enhance basic pattern matching"""
        enhanced_results = basic_results.copy()
        
        # Enhance tenant detection using context
        if enhanced_results.get('tenant') == "Not found":
            enhanced_results['tenant'] = self._smart_tenant_detection(text)
        
        # Enhance agent name detection using context
        if enhanced_results.get('agent_name') == "Not found":
            enhanced_results['agent_name'] = self._smart_agent_detection(text)
        
        # Enhance property type detection using business keywords
        if enhanced_results.get('property_type') == "Not found":
            enhanced_results['property_type'] = self._smart_property_type_detection(text)
        
        # Cross-validate and improve address detection
        enhanced_results['address'] = self._improve_address_detection(text, enhanced_results.get('address'))
        
        return enhanced_results
    
    def _smart_tenant_detection(self, text: str) -> str:
        """Intelligent tenant detection using context and business keywords"""
        lines = text.split('\n')
        
        # Look for business names near business keywords
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            # Check if line contains business indicators
            if any(keyword in line_lower for keyword in self.business_keywords):
                # Look for capitalized words (likely business names) in surrounding lines
                search_range = lines[max(0, i-2):i+3]
                
                for search_line in search_range:
                    # Find capitalized words that could be business names
                    words = search_line.split()
                    capitalized_sequences = []
                    current_sequence = []
                    
                    for word in words:
                        clean_word = word.strip(string.punctuation)
                        if clean_word and clean_word[0].isupper() and len(clean_word) > 1:
                            current_sequence.append(clean_word)
                        else:
                            if len(current_sequence) >= 1:
                                capitalized_sequences.append(' '.join(current_sequence))
                            current_sequence = []
                    
                    # Add final sequence
                    if len(current_sequence) >= 1:
                        capitalized_sequences.append(' '.join(current_sequence))
                    
                    # Return the longest capitalized sequence (likely business name)
                    if capitalized_sequences:
                        best_match = max(capitalized_sequences, key=len)
                        if len(best_match) > 3:  # Minimum length filter
                            return best_match
        
        # Fallback: look for common business name patterns
        business_patterns = [
            r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(?:LLC|Inc|Corp|Co|Restaurant|Store|Shop|Cafe)))",
            r"([A-Z][a-z]+\'s(?:\s+[A-Z][a-z]+)*)",  # Possessive names like "McDonald's"
        ]
        
        for pattern in business_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        
        return "Not found"
    
    def _smart_agent_detection(self, text: str) -> str:
        """Intelligent agent name detection using context"""
        lines = text.split('\n')
        
        # Look for names near agent titles
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            if any(title in line_lower for title in self.agent_titles):
                # Look for names in the same line or surrounding lines
                search_range = lines[max(0, i-1):i+2]
                
                for search_line in search_range:
                    # Find person names (2+ capitalized words)
                    name_pattern = r'\b([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b'
                    names = re.findall(name_pattern, search_line)
                    
                    for name in names:
                        # Filter out common non-name words
                        words = name.split()
                        if all(word.lower() not in ['for', 'more', 'information', 'contact', 'call', 'email'] for word in words):
                            return name
        
        # Fallback: look for "Contact:" patterns
        contact_patterns = [
            r'(?:Contact|Agent|Broker):\s*([A-Z][a-z]+\s+[A-Z][a-z]+)',
            r'([A-Z][a-z]+\s+[A-Z][a-z]+)(?:\s*-\s*Agent|\s*-\s*Broker)'
        ]
        
        for pattern in contact_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        
        return "Not found"
    
    def _smart_property_type_detection(self, text: str) -> str:
        """Detect property type using business keywords and context"""
        text_lower = text.lower()
        
        # Count occurrences of business keywords
        keyword_counts = Counter()
        for keyword in self.business_keywords:
            count = text_lower.count(keyword)
            if count > 0:
                keyword_counts[keyword] = count
        
        if keyword_counts:
            # Return the most frequent business type
            most_common = keyword_counts.most_common(1)[0][0]
            return most_common.title()
        
        # Fallback to property indicators
        for indicator in self.property_indicators:
            if indicator in text_lower:
                return "Commercial Property"
        
        return "Not found"
    
    def _improve_address_detection(self, text: str, current_address: str) -> str:
        """Improve address detection using context and validation"""
        if current_address and current_address != "Not found":
            return current_address
        
        # Enhanced address patterns
        enhanced_patterns = [
            r'(\d+\s+[A-Za-z\s\-\']+(?:Street|St\.?|Avenue|Ave\.?|Road|Rd\.?|Drive|Dr\.?|Lane|Ln\.?|Boulevard|Blvd\.?|Way|Place|Pl\.?|Court|Ct\.?)(?:\s*,\s*[A-Za-z\s]+,\s*[A-Z]{2})?)',
            r'(?:Located at|Address:|Property:|Site:)\s*([^\n]+)',
            r'(\d+\s+[A-Za-z0-9\s\-\'\.]+,\s*[A-Za-z\s]+,\s*[A-Z]{2}\s*\d{5})',
        ]
        
        for pattern in enhanced_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                # Return the longest address (likely most complete)
                best_address = max(matches, key=len)
                return best_address.strip()
        
        return "Not found"
    
    def _calculate_enhanced_confidence(self, enhanced_results: Dict[str, str], original_scores: Dict[str, float]) -> Dict[str, float]:
        """Calculate confidence scores for enhanced results"""
        confidence_scores = original_scores.copy()
        
        # Boost confidence for enhanced detections
        for field, value in enhanced_results.items():
            if value != "Not found" and original_scores.get(field, 0) == 0:
                # Assign medium confidence for AI-enhanced detections
                confidence_scores[field] = 0.7
            elif value != "Not found" and original_scores.get(field, 0) > 0:
                # Boost existing confidence slightly
                confidence_scores[field] = min(original_scores[field] + 0.1, 1.0)
        
        return confidence_scores

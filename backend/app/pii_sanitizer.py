import re
from typing import Dict, List

class PIISanitizer:
    def __init__(self):
        # PII patterns
        self.patterns = {
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "phone": r'\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.]?([0-9]{3})[-.]?([0-9]{4})\b',
            "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
            "credit_card": r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            "api_key": r'\b[A-Za-z0-9]{32,}\b',
            "ip_address": r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
        }
        
        self.replacements = {
            "email": "[EMAIL]",
            "phone": "[PHONE]",
            "ssn": "[SSN]",
            "credit_card": "[CREDIT_CARD]",
            "api_key": "[API_KEY]",
            "ip_address": "[IP_ADDRESS]",
        }
    
    def sanitize(self, text: str) -> str:
        """Sanitize text by masking PII"""
        sanitized = text
        
        for pattern_name, pattern in self.patterns.items():
            replacement = self.replacements[pattern_name]
            sanitized = re.sub(pattern, replacement, sanitized)
        
        return sanitized
    
    def detect_pii(self, text: str) -> List[Dict]:
        """Detect PII in text without sanitizing"""
        detected = []
        
        for pattern_name, pattern in self.patterns.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                detected.append({
                    "type": pattern_name,
                    "value": match.group(),
                    "start": match.start(),
                    "end": match.end()
                })
        
        return detected

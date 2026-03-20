"""
Civic Eye - AI Image Analyzer
==============================
Uses Ollama local vision models (llava) to analyze uploaded complaint photos and determine:
1. Issue category detection (drainage, garbage, pothole, electricity, streetlight, water)
2. Fake/AI-generated image detection
3. Issue severity and priority level
4. Detected hazards and safety concerns

This provides real AI-powered image analysis running locally via Ollama.
"""

import os
import base64
import requests
import json
from PIL import Image
import io

# Ollama API configuration
OLLAMA_BASE_URL = os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434')
OLLAMA_VISION_MODEL = os.environ.get('OLLAMA_VISION_MODEL', 'llava')

# Issue categories for civic complaints
CIVIC_CATEGORIES = [
    'Drainage',
    'Garbage', 
    'Road',  # Includes potholes
    'Electricity',
    'Streetlight',
    'Water',
    'Other'
]


class OllamaImageAnalyzer:
    """AI-powered image analyzer using Ollama local vision models."""
    
    def __init__(self, model_name=None, base_url=None):
        """
        Initialize the Ollama image analyzer.
        
        Args:
            model_name: Ollama vision model name (default: llava)
            base_url: Ollama API base URL (default: http://localhost:11434)
        """
        self.model_name = model_name or OLLAMA_VISION_MODEL
        self.base_url = base_url or OLLAMA_BASE_URL
        self.is_available = self._check_ollama_available()
        
        if self.is_available:
            print(f"✓ Ollama Image Analyzer initialized with {self.model_name}")
        else:
            print(f"⚠ Ollama not available at {self.base_url}. Using fallback analysis.")
    
    def _check_ollama_available(self):
        """Check if Ollama server is running and model is available."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m.get('name', '').split(':')[0] for m in models]
                return self.model_name.split(':')[0] in model_names
        except Exception as e:
            print(f"Ollama check failed: {e}")
        return False
    
    def _image_to_base64(self, image_path):
        """Convert image file to base64 string."""
        with open(image_path, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')
    
    def _call_ollama_vision(self, image_path, prompt):
        """
        Call Ollama vision API with an image and prompt.
        
        Args:
            image_path: Path to the image file
            prompt: Text prompt for the model
            
        Returns:
            Model response text or None on error
        """
        try:
            image_base64 = self._image_to_base64(image_path)
            
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "images": [image_base64],
                "stream": False
            }
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json().get('response', '')
            else:
                print(f"Ollama API error: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Ollama vision call failed: {e}")
            return None
    
    def detect_category(self, image_path):
        """
        Detect the civic issue category from an uploaded image.
        
        Args:
            image_path: Path to the uploaded image
            
        Returns:
            dict with: detected_category, confidence, description
        """
        if not self.is_available:
            return self._fallback_category_detection()
        
        prompt = """Analyze this image and determine what type of civic/municipal issue it shows.

Choose EXACTLY ONE category from this list:
- Drainage (blocked drains, sewage overflow, flooding, water logging)
- Garbage (waste accumulation, trash, improper disposal, littering)
- Road (potholes, road damage, cracks, broken pavement)
- Electricity (exposed wires, damaged poles, electrical hazards)
- Streetlight (broken lights, non-functioning street lamps)
- Water (pipe leaks, water supply issues, contamination)
- Other (if none of the above clearly match)

Respond in this EXACT format:
CATEGORY: [one word from the list above]
CONFIDENCE: [HIGH/MEDIUM/LOW]
DESCRIPTION: [one sentence describing what you see]"""

        response = self._call_ollama_vision(image_path, prompt)
        
        if response:
            return self._parse_category_response(response)
        else:
            return self._fallback_category_detection()
    
    def _parse_category_response(self, response_text):
        """Parse the category detection response."""
        result = {
            'detected_category': 'Other',
            'confidence': 'LOW',
            'description': 'Unable to determine category'
        }
        
        try:
            lines = response_text.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line.upper().startswith('CATEGORY:'):
                    category = line.split(':', 1)[1].strip()
                    # Match to valid categories
                    for valid_cat in CIVIC_CATEGORIES:
                        if valid_cat.lower() in category.lower():
                            result['detected_category'] = valid_cat
                            break
                
                elif line.upper().startswith('CONFIDENCE:'):
                    conf = line.split(':', 1)[1].strip().upper()
                    if conf in ['HIGH', 'MEDIUM', 'LOW']:
                        result['confidence'] = conf
                
                elif line.upper().startswith('DESCRIPTION:'):
                    result['description'] = line.split(':', 1)[1].strip()
        
        except Exception as e:
            print(f"Error parsing category response: {e}")
        
        return result
    
    def _fallback_category_detection(self):
        """Fallback when Ollama is not available."""
        return {
            'detected_category': 'Other',
            'confidence': 'LOW',
            'description': 'AI analysis not available - please select category manually'
        }
    
    def validate_image_authenticity(self, image_path):
        """
        Check if an image is authentic (real photo) or fake/AI-generated.
        
        Args:
            image_path: Path to the uploaded image
            
        Returns:
            dict with: is_authentic, confidence, rejection_reason
        """
        if not self.is_available:
            # If Ollama not available, accept all images with warning
            return {
                'is_authentic': True,
                'confidence': 'LOW',
                'rejection_reason': None,
                'analysis_available': False
            }
        
        prompt = """Analyze this image carefully to determine if it is:
1. A REAL photograph taken of an actual scene/location
2. An AI-GENERATED image (created by DALL-E, Midjourney, Stable Diffusion, etc.)
3. A STOCK PHOTO or obviously staged/fake image
4. A SCREENSHOT or image of a screen/document

Look for these signs of AI-generated or fake images:
- Unnatural textures or patterns
- Distorted text or signs
- Unusual lighting or shadows
- Perfect/unrealistic elements
- Watermarks from AI tools or stock photo sites
- Repeating patterns or artifacts
- Anatomically incorrect features
- Too perfect or surreal quality

Respond in this EXACT format:
IS_AUTHENTIC: [YES/NO]
IMAGE_TYPE: [REAL_PHOTO/AI_GENERATED/STOCK_PHOTO/SCREENSHOT/UNKNOWN]
CONFIDENCE: [HIGH/MEDIUM/LOW]
REASON: [one sentence explanation]"""

        response = self._call_ollama_vision(image_path, prompt)
        
        if response:
            return self._parse_authenticity_response(response)
        else:
            return {
                'is_authentic': True,
                'confidence': 'LOW',
                'rejection_reason': None,
                'analysis_available': False
            }
    
    def _parse_authenticity_response(self, response_text):
        """Parse the authenticity validation response."""
        result = {
            'is_authentic': True,
            'image_type': 'UNKNOWN',
            'confidence': 'MEDIUM',
            'rejection_reason': None,
            'analysis_available': True
        }
        
        try:
            lines = response_text.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line.upper().startswith('IS_AUTHENTIC:'):
                    value = line.split(':', 1)[1].strip().upper()
                    result['is_authentic'] = value == 'YES'
                
                elif line.upper().startswith('IMAGE_TYPE:'):
                    result['image_type'] = line.split(':', 1)[1].strip().upper()
                
                elif line.upper().startswith('CONFIDENCE:'):
                    conf = line.split(':', 1)[1].strip().upper()
                    if conf in ['HIGH', 'MEDIUM', 'LOW']:
                        result['confidence'] = conf
                
                elif line.upper().startswith('REASON:'):
                    reason = line.split(':', 1)[1].strip()
                    if not result['is_authentic']:
                        result['rejection_reason'] = reason
            
            # Set rejection reason based on image type if not authentic
            if not result['is_authentic'] and not result['rejection_reason']:
                type_reasons = {
                    'AI_GENERATED': 'This image appears to be AI-generated. Please upload a real photograph of the issue.',
                    'STOCK_PHOTO': 'This appears to be a stock photo. Please upload an original photograph of the actual issue.',
                    'SCREENSHOT': 'Screenshots are not accepted. Please upload a photograph of the actual issue.'
                }
                result['rejection_reason'] = type_reasons.get(
                    result['image_type'],
                    'This image does not appear to be an authentic photograph of a civic issue.'
                )
        
        except Exception as e:
            print(f"Error parsing authenticity response: {e}")
        
        return result
    
    def analyze_image(self, image_path, category=None, location_type=None):
        """
        Full image analysis: category detection + priority + authenticity.
        
        Args:
            image_path: Path to the uploaded image file
            category: User-selected category (optional, for validation)
            location_type: User-selected location type
        
        Returns:
            dict with complete analysis results
        """
        # First, validate authenticity
        authenticity = self.validate_image_authenticity(image_path)
        
        # If image is not authentic, return early with rejection
        if not authenticity['is_authentic']:
            return {
                'is_valid': False,
                'rejection_reason': authenticity['rejection_reason'],
                'image_type': authenticity.get('image_type', 'UNKNOWN'),
                'detected_category': None,
                'priority_level': None,
                'severity_score': None,
                'ai_analyzed': True
            }
        
        # Detect category if image is authentic
        category_result = self.detect_category(image_path)
        
        # Analyze for priority and severity
        priority_result = self._analyze_priority(image_path, 
                                                  category_result['detected_category'], 
                                                  location_type)
        
        return {
            'is_valid': True,
            'rejection_reason': None,
            'detected_category': category_result['detected_category'],
            'category_confidence': category_result['confidence'],
            'category_description': category_result['description'],
            'priority_level': priority_result['priority_level'],
            'severity_score': priority_result['severity_score'],
            'detected_issues': priority_result.get('detected_issues', []),
            'safety_hazards': priority_result.get('safety_hazards', []),
            'recommendation': priority_result.get('recommendation', ''),
            'ai_analyzed': True
        }
    
    def _analyze_priority(self, image_path, category, location_type):
        """Analyze image for priority and severity."""
        if not self.is_available:
            return self._fallback_priority_analysis(category, location_type)
        
        prompt = f"""Analyze this civic issue image for priority assessment.

Category: {category or 'Unknown'}
Location Type: {location_type or 'Unknown'}

Assess the severity and urgency of this issue.

Respond in this EXACT format:
PRIORITY: [HIGH/MEDIUM/LOW]
SEVERITY_SCORE: [1-100]
ISSUES: [comma-separated list of issues visible]
HAZARDS: [comma-separated safety hazards, or "None"]
RECOMMENDATION: [one sentence action recommendation]

Priority Guidelines:
- HIGH: Immediate danger, health hazards, blocked access, near schools/hospitals
- MEDIUM: Needs attention soon, public inconvenience, sanitation concerns
- LOW: Minor issues, aesthetic problems, can wait for scheduled maintenance"""

        response = self._call_ollama_vision(image_path, prompt)
        
        if response:
            return self._parse_priority_response(response, category, location_type)
        else:
            return self._fallback_priority_analysis(category, location_type)
    
    def _parse_priority_response(self, response_text, category, location_type):
        """Parse priority analysis response."""
        result = {
            'priority_level': 'MEDIUM',
            'severity_score': 50,
            'detected_issues': [],
            'safety_hazards': [],
            'recommendation': ''
        }
        
        try:
            lines = response_text.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line.upper().startswith('PRIORITY:'):
                    level = line.split(':', 1)[1].strip().upper()
                    if level in ['HIGH', 'MEDIUM', 'LOW']:
                        result['priority_level'] = level
                
                elif line.upper().startswith('SEVERITY_SCORE:'):
                    try:
                        score = int(''.join(filter(str.isdigit, line.split(':', 1)[1][:5])))
                        result['severity_score'] = max(1, min(100, score))
                    except:
                        pass
                
                elif line.upper().startswith('ISSUES:'):
                    issues = line.split(':', 1)[1].strip()
                    result['detected_issues'] = [i.strip() for i in issues.split(',') if i.strip()]
                
                elif line.upper().startswith('HAZARDS:'):
                    hazards = line.split(':', 1)[1].strip()
                    if hazards.lower() != 'none':
                        result['safety_hazards'] = [h.strip() for h in hazards.split(',') if h.strip()]
                
                elif line.upper().startswith('RECOMMENDATION:'):
                    result['recommendation'] = line.split(':', 1)[1].strip()
        
        except Exception as e:
            print(f"Error parsing priority response: {e}")
        
        # Apply location-based boost for critical locations
        if location_type in ['Near Hospital', 'Near School']:
            if result['priority_level'] == 'MEDIUM':
                result['priority_level'] = 'HIGH'
            result['severity_score'] = min(100, result['severity_score'] + 20)
        
        return result
    
    def _fallback_priority_analysis(self, category, location_type):
        """Fallback priority analysis when Ollama is not available."""
        # Category severity weights
        category_weights = {
            'Electricity': 0.95,
            'Drainage': 0.85,
            'Water': 0.80,
            'Road': 0.70,
            'Garbage': 0.50,
            'Streetlight': 0.60,
            'Other': 0.40
        }
        
        # Location severity weights
        location_weights = {
            'Near Hospital': 1.0,
            'Near School': 1.0,
            'Residential': 0.7,
            'Public Road': 0.6,
            'Commercial': 0.5,
            'Other': 0.3
        }
        
        cat_weight = category_weights.get(category, 0.5)
        loc_weight = location_weights.get(location_type, 0.5)
        
        severity_score = int((cat_weight * 0.6 + loc_weight * 0.4) * 100)
        
        if severity_score >= 75:
            priority_level = 'HIGH'
        elif severity_score >= 50:
            priority_level = 'MEDIUM'
        else:
            priority_level = 'LOW'
        
        return {
            'priority_level': priority_level,
            'severity_score': severity_score,
            'detected_issues': [f'{category} issue detected'],
            'safety_hazards': [],
            'recommendation': f'Address {category.lower()} issue in {location_type.lower()} area'
        }


# Global instance
_analyzer = None

def get_analyzer():
    """Get or create the global OllamaImageAnalyzer instance."""
    global _analyzer
    if _analyzer is None:
        _analyzer = OllamaImageAnalyzer()
    return _analyzer


def analyze_complaint_image(image_path, category=None, location_type=None):
    """
    Convenience function to analyze a complaint image.
    
    Args:
        image_path: Path to the uploaded image
        category: Category of the complaint (optional)
        location_type: Type of location
    
    Returns:
        Analysis results dict
    """
    analyzer = get_analyzer()
    return analyzer.analyze_image(image_path, category, location_type)


def detect_category_from_image(image_path):
    """
    Detect the issue category from an image.
    
    Args:
        image_path: Path to the uploaded image
    
    Returns:
        Category detection result dict
    """
    analyzer = get_analyzer()
    return analyzer.detect_category(image_path)


def validate_image_authenticity(image_path):
    """
    Validate if an image is authentic (not AI-generated or fake).
    
    Args:
        image_path: Path to the uploaded image
    
    Returns:
        Authenticity validation result dict
    """
    analyzer = get_analyzer()
    return analyzer.validate_image_authenticity(image_path)


# Test the module if run directly
if __name__ == '__main__':
    print("=" * 60)
    print("Civic Eye - Ollama Image Analyzer Test")
    print("=" * 60)
    
    analyzer = OllamaImageAnalyzer()
    
    print(f"\nOllama Available: {analyzer.is_available}")
    print(f"Model: {analyzer.model_name}")
    print(f"Base URL: {analyzer.base_url}")
    
    # Test fallback analysis
    result = analyzer._fallback_priority_analysis('Drainage', 'Near School')
    print("\nTest: Fallback Analysis (Drainage near School)")
    print(f"  Priority: {result['priority_level']}")
    print(f"  Severity: {result['severity_score']}")
    
    print("\n" + "=" * 60)
    print("To test with real images, call from the API endpoints.")
    print("=" * 60)

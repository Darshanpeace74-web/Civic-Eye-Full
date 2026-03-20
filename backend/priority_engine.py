"""
Civic Eye - AI Priority Engine
==============================
Explainable rule-based priority calculation for complaint prioritization.

This module implements a transparent, interpretable scoring system that
authorities can understand and trust. No black-box deep learning.

PRIORITY FORMULA:
-----------------
Priority Score = (Location Weight × 0.4) + 
                 (Issue Severity × 0.3) + 
                 (User Urgency × 0.2) + 
                 (Image Risk Signal × 0.1)

WEIGHT RATIONALE:
-----------------
- Location (40%): Public safety locations like hospitals/schools need faster response
- Issue Severity (30%): Electricity and drainage issues pose immediate danger
- User Urgency (20%): Citizen's assessment matters but isn't the only factor
- Image Evidence (10%): Visual proof helps verify the issue's severity

OUTPUT:
-------
- Priority Level: HIGH (>0.7), MEDIUM (0.4-0.7), LOW (<0.4)
- Confidence: Based on data completeness and consistency
"""


# ============================================================================
# WEIGHT DEFINITIONS (Easily adjustable for different municipalities)
# ============================================================================

# Location weights - Higher weight for public safety sensitive areas
LOCATION_WEIGHTS = {
    'hospital': 1.0,      # Medical facility - highest priority
    'school': 1.0,        # Children's safety - highest priority
    'residential': 0.7,   # Affects families directly
    'public_road': 0.5,   # General public inconvenience
    'commercial': 0.4,    # Business area
    'other': 0.3          # Default/unspecified
}

# Issue category severity - Based on potential harm/danger
ISSUE_SEVERITY_WEIGHTS = {
    'electricity': 1.0,   # Electrocution risk, fire hazard
    'drainage': 0.8,      # Disease, flooding risk
    'water': 0.8,         # Essential service, health risk
    'road': 0.6,          # Accident risk
    'garbage': 0.4,       # Health/hygiene but less urgent
    'streetlight': 0.5,   # Safety at night
    'other': 0.3          # General issues
}

# User-reported urgency mapping
URGENCY_WEIGHTS = {
    'high': 1.0,
    'medium': 0.6,
    'low': 0.3
}

# Evidence impact - Having visual proof increases confidence
IMAGE_WEIGHTS = {
    True: 1.0,   # Image/document provided
    False: 0.5   # No evidence attached
}

# Formula weights (must sum to 1.0)
FORMULA_WEIGHTS = {
    'location': 0.4,
    'severity': 0.3,
    'urgency': 0.2,
    'image': 0.1
}


# ============================================================================
# PRIORITY CALCULATION FUNCTIONS
# ============================================================================

def normalize_category(category: str) -> str:
    """
    Normalize category string for consistent lookup.
    Handles variations like 'Electricity', 'ELECTRICITY', 'electricity issue'.
    """
    category = category.lower().strip()
    
    # Map common variations to standard keys
    category_mapping = {
        'electricity': 'electricity',
        'electrical': 'electricity',
        'power': 'electricity',
        'drainage': 'drainage',
        'drain': 'drainage',
        'sewage': 'drainage',
        'road': 'road',
        'pothole': 'road',
        'street': 'road',
        'garbage': 'garbage',
        'waste': 'garbage',
        'trash': 'garbage',
        'water': 'water',
        'water supply': 'water',
        'streetlight': 'streetlight',
        'light': 'streetlight',
    }
    
    for key, value in category_mapping.items():
        if key in category:
            return value
    
    return 'other'


def normalize_location(location_type: str) -> str:
    """
    Normalize location type for consistent lookup.
    """
    location = location_type.lower().strip()
    
    location_mapping = {
        'hospital': 'hospital',
        'medical': 'hospital',
        'clinic': 'hospital',
        'school': 'school',
        'college': 'school',
        'university': 'school',
        'residential': 'residential',
        'home': 'residential',
        'apartment': 'residential',
        'public road': 'public_road',
        'highway': 'public_road',
        'main road': 'public_road',
        'commercial': 'commercial',
        'market': 'commercial',
        'shop': 'commercial',
    }
    
    for key, value in location_mapping.items():
        if key in location:
            return value
    
    return 'other'


def calculate_priority(
    category: str,
    location_type: str,
    urgency: str,
    has_image: bool = False
) -> dict:
    """
    Calculate priority score using the weighted formula.
    
    Args:
        category: Issue category (Drainage, Road, Garbage, Electricity, etc.)
        location_type: Type of location (Near School, Hospital, Residential, etc.)
        urgency: User-reported urgency (Low, Medium, High)
        has_image: Whether evidence image/document is attached
    
    Returns:
        Dictionary with priority_score, priority_level, confidence, and breakdown
    
    Example:
        >>> result = calculate_priority('Electricity', 'Near Hospital', 'High', True)
        >>> print(result['priority_level'])  # 'HIGH'
        >>> print(result['priority_score'])  # 0.95
    """
    
    # Normalize inputs for lookup
    norm_category = normalize_category(category)
    norm_location = normalize_location(location_type)
    norm_urgency = urgency.lower().strip()
    
    # Get individual weights with fallbacks
    location_weight = LOCATION_WEIGHTS.get(norm_location, 0.3)
    severity_weight = ISSUE_SEVERITY_WEIGHTS.get(norm_category, 0.3)
    urgency_weight = URGENCY_WEIGHTS.get(norm_urgency, 0.3)
    image_weight = IMAGE_WEIGHTS.get(has_image, 0.5)
    
    # Calculate weighted priority score
    # Formula: Score = (L × 0.4) + (S × 0.3) + (U × 0.2) + (I × 0.1)
    priority_score = (
        (location_weight * FORMULA_WEIGHTS['location']) +
        (severity_weight * FORMULA_WEIGHTS['severity']) +
        (urgency_weight * FORMULA_WEIGHTS['urgency']) +
        (image_weight * FORMULA_WEIGHTS['image'])
    )
    
    # Round to 2 decimal places
    priority_score = round(priority_score, 2)
    
    # Determine priority level based on score thresholds
    if priority_score >= 0.7:
        priority_level = 'HIGH'
    elif priority_score >= 0.4:
        priority_level = 'MEDIUM'
    else:
        priority_level = 'LOW'
    
    # Calculate confidence based on data quality and consistency
    confidence = calculate_confidence(
        category=norm_category,
        location_type=norm_location,
        urgency=norm_urgency,
        has_image=has_image,
        priority_score=priority_score
    )
    
    # Build detailed breakdown for explainability
    breakdown = {
        'location': {
            'input': location_type,
            'normalized': norm_location,
            'weight': location_weight,
            'contribution': round(location_weight * FORMULA_WEIGHTS['location'], 3)
        },
        'severity': {
            'input': category,
            'normalized': norm_category,
            'weight': severity_weight,
            'contribution': round(severity_weight * FORMULA_WEIGHTS['severity'], 3)
        },
        'urgency': {
            'input': urgency,
            'normalized': norm_urgency,
            'weight': urgency_weight,
            'contribution': round(urgency_weight * FORMULA_WEIGHTS['urgency'], 3)
        },
        'image_evidence': {
            'has_image': has_image,
            'weight': image_weight,
            'contribution': round(image_weight * FORMULA_WEIGHTS['image'], 3)
        }
    }
    
    return {
        'priority_score': priority_score,
        'priority_level': priority_level,
        'confidence': confidence,
        'breakdown': breakdown,
        'explanation': generate_explanation(priority_level, breakdown)
    }


def calculate_confidence(
    category: str,
    location_type: str,
    urgency: str,
    has_image: bool,
    priority_score: float
) -> float:
    """
    Calculate confidence percentage based on:
    1. Data completeness - All fields properly recognized
    2. Consistency check - Urgency aligns with calculated priority
    3. Evidence availability - Image increases confidence
    
    Returns confidence as percentage (0-100).
    """
    confidence = 70  # Base confidence
    
    # +10 if category is recognized (not 'other')
    if category != 'other':
        confidence += 10
    
    # +10 if location is recognized (not 'other')
    if location_type != 'other':
        confidence += 10
    
    # +5 if image evidence is available
    if has_image:
        confidence += 5
    
    # +5 for consistency between user urgency and calculated priority
    urgency_priority_map = {'high': 'HIGH', 'medium': 'MEDIUM', 'low': 'LOW'}
    if priority_score >= 0.7 and urgency == 'high':
        confidence += 5
    elif 0.4 <= priority_score < 0.7 and urgency == 'medium':
        confidence += 5
    elif priority_score < 0.4 and urgency == 'low':
        confidence += 5
    
    return min(confidence, 100)  # Cap at 100%


def generate_explanation(priority_level: str, breakdown: dict) -> str:
    """
    Generate a human-readable explanation of the priority decision.
    This helps administrators understand why an issue was prioritized.
    """
    explanations = []
    
    # Location impact
    loc = breakdown['location']
    if loc['weight'] >= 0.8:
        explanations.append(
            f"Location near {loc['normalized']} requires urgent attention for public safety"
        )
    
    # Severity impact
    sev = breakdown['severity']
    if sev['weight'] >= 0.8:
        explanations.append(
            f"{sev['input']} issues pose immediate risk and are prioritized"
        )
    
    # Urgency impact
    urg = breakdown['urgency']
    if urg['normalized'] == 'high':
        explanations.append("Citizen reported high urgency")
    
    # Evidence impact
    if breakdown['image_evidence']['has_image']:
        explanations.append("Visual evidence provided supports the complaint")
    
    if not explanations:
        explanations.append("Standard priority based on available information")
    
    return "; ".join(explanations)


# ============================================================================
# BATCH PROCESSING FOR ADMIN DASHBOARD
# ============================================================================

def rank_complaints(complaints: list) -> list:
    """
    Sort a list of complaints by priority score (descending).
    Used by admin dashboard to show most urgent issues first.
    
    Args:
        complaints: List of complaint dictionaries with priority_score
    
    Returns:
        Sorted list with rank numbers added
    """
    # Sort by priority score descending
    sorted_complaints = sorted(
        complaints,
        key=lambda x: x.get('priority_score', 0),
        reverse=True
    )
    
    # Add rank numbers
    for i, complaint in enumerate(sorted_complaints, 1):
        complaint['rank'] = i
    
    return sorted_complaints


# ============================================================================
# TESTING / DEMO
# ============================================================================

if __name__ == '__main__':
    # Demo: Test priority calculation
    print("=" * 60)
    print("CIVIC EYE - Priority Engine Demo")
    print("=" * 60)
    
    test_cases = [
        ('Electricity', 'Near Hospital', 'High', True),
        ('Garbage', 'Residential', 'Low', False),
        ('Drainage', 'Near School', 'Medium', True),
        ('Road', 'Public Road', 'High', False),
    ]
    
    for category, location, urgency, has_image in test_cases:
        result = calculate_priority(category, location, urgency, has_image)
        print(f"\nIssue: {category} at {location}")
        print(f"Urgency: {urgency}, Evidence: {'Yes' if has_image else 'No'}")
        print(f"→ Priority: {result['priority_level']} (Score: {result['priority_score']})")
        print(f"→ Confidence: {result['confidence']}%")
        print(f"→ Reason: {result['explanation']}")

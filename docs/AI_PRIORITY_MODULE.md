# Explainable AI Priority Analysis Module

## Civic Eye - Priority Scoring System

---

## 1. Overview

The Priority Analysis Module uses a **rule-based weighted scoring algorithm** to determine the urgency of civic complaints. This approach ensures:

- ✅ **Full Transparency** - Every score can be traced back to its components
- ✅ **No Black Box** - Citizens and admins understand why issues are prioritized
- ✅ **Fast Processing** - No model training or heavy computation
- ✅ **Auditable** - Logic can be reviewed and adjusted by authorities

---

## 2. Priority Scoring Formula

```
Priority Score = (L × 0.40) + (S × 0.30) + (U × 0.20) + (E × 0.10)
```

Where:
| Symbol | Parameter | Weight | Justification |
|--------|-----------|--------|---------------|
| **L** | Location Factor | 40% | Issues near sensitive areas (hospitals, schools) affect more vulnerable populations |
| **S** | Severity Factor | 30% | Some issue types inherently pose greater risks (electricity > garbage) |
| **U** | Urgency Factor | 20% | Citizen's reported urgency reflects on-ground situation |
| **E** | Evidence Factor | 10% | Image/document uploads help verify authenticity |

---

## 3. Weight Tables

### 3.1 Location Weights (L)

| Location Type | Weight | Rationale |
|---------------|--------|-----------|
| Near Hospital | 1.0 | Critical infrastructure, affects patient safety |
| Near School | 1.0 | Child safety is paramount |
| Residential Area | 0.7 | High population density, daily life impact |
| Public Road | 0.5 | Affects commuters and traffic flow |
| Commercial Area | 0.4 | Business impact, generally less urgent |
| Other | 0.3 | General/unspecified locations |

### 3.2 Issue Severity Weights (S)

| Category | Weight | Rationale |
|----------|--------|-----------|
| Electricity | 1.0 | Safety hazard (fires, electrocution risk) |
| Water Supply | 0.9 | Essential for health and daily life |
| Drainage | 0.8 | Health hazard, waterborne diseases |
| Road/Pothole | 0.6 | Accident risk for vehicles/pedestrians |
| Streetlight | 0.5 | Safety concern at night |
| Garbage | 0.4 | Sanitation issue, less immediate danger |
| Other | 0.3 | Unclassified issues |

### 3.3 User Urgency Weights (U)

| Urgency | Weight | Description |
|---------|--------|-------------|
| High | 1.0 | Immediate attention required |
| Medium | 0.6 | Needs attention within days |
| Low | 0.3 | Can be addressed within weeks |

### 3.4 Evidence Weights (E)

| Evidence | Weight | Rationale |
|----------|--------|-----------|
| Image Uploaded | 1.0 | Visual proof increases credibility |
| Document Uploaded | 0.8 | Supporting documentation provided |
| No Upload | 0.5 | Report still valid, but unverified |

---

## 4. Priority Level Thresholds

| Score Range | Priority Level | Action |
|-------------|----------------|--------|
| ≥ 0.70 | **HIGH** 🔴 | Immediate attention, resolve within 24-48 hours |
| 0.40 - 0.69 | **MEDIUM** 🟡 | Address within 3-7 days |
| < 0.40 | **LOW** 🟢 | Schedule for routine maintenance |

---

## 5. Confidence Score Calculation

The confidence score reflects how reliably the priority can be determined:

```
Base Confidence = 70%

Bonuses:
  + 10% if category is specific (not "Other")
  + 10% if location is specific (not "Other")
  +  5% if evidence is uploaded
  +  5% if GPS coordinates captured

Maximum Confidence = 100%
```

---

## 6. Step-by-Step Pseudocode

```
FUNCTION calculate_priority(category, location_type, urgency, has_image)

    // Step 1: Look up weights from tables
    location_weight = LOCATION_WEIGHTS[location_type] or 0.3
    severity_weight = SEVERITY_WEIGHTS[category] or 0.3
    urgency_weight = URGENCY_WEIGHTS[urgency] or 0.3
    evidence_weight = 1.0 if has_image else 0.5

    // Step 2: Calculate weighted score
    score = (location_weight × 0.40) +
            (severity_weight × 0.30) +
            (urgency_weight × 0.20) +
            (evidence_weight × 0.10)

    // Step 3: Determine priority level
    IF score >= 0.70:
        priority_level = "HIGH"
    ELSE IF score >= 0.40:
        priority_level = "MEDIUM"
    ELSE:
        priority_level = "LOW"

    // Step 4: Calculate confidence
    confidence = 70
    IF category != "Other": confidence += 10
    IF location_type != "Other": confidence += 10
    IF has_image: confidence += 5
    confidence = MIN(confidence, 100)

    // Step 5: Generate explanation
    explanation = generate_breakdown(
        location_weight, severity_weight, 
        urgency_weight, evidence_weight
    )

    RETURN {
        score: score,
        level: priority_level,
        confidence: confidence,
        explanation: explanation
    }
END FUNCTION
```

---

## 7. Example Cases

### Example 1: HIGH Priority
```
Input:
  - Category: Electricity
  - Location: Near Hospital
  - Urgency: High
  - Image: Yes

Calculation:
  L = 1.0 × 0.40 = 0.40
  S = 1.0 × 0.30 = 0.30
  U = 1.0 × 0.20 = 0.20
  E = 1.0 × 0.10 = 0.10
  ─────────────────────
  Score = 1.00

Output:
  Priority: HIGH 🔴
  Score: 100%
  Confidence: 95%
  Explanation: "Electricity issue near hospital requires immediate attention"
```

### Example 2: MEDIUM Priority
```
Input:
  - Category: Road
  - Location: Residential
  - Urgency: Medium
  - Image: Yes

Calculation:
  L = 0.7 × 0.40 = 0.28
  S = 0.6 × 0.30 = 0.18
  U = 0.6 × 0.20 = 0.12
  E = 1.0 × 0.10 = 0.10
  ─────────────────────
  Score = 0.68

Output:
  Priority: MEDIUM 🟡
  Score: 68%
  Confidence: 95%
  Explanation: "Road issue in residential area, moderate urgency"
```

### Example 3: MEDIUM-LOW Priority
```
Input:
  - Category: Garbage
  - Location: Commercial
  - Urgency: Low
  - Image: No

Calculation:
  L = 0.4 × 0.40 = 0.16
  S = 0.4 × 0.30 = 0.12
  U = 0.3 × 0.20 = 0.06
  E = 0.5 × 0.10 = 0.05
  ─────────────────────
  Score = 0.39

Output:
  Priority: LOW 🟢
  Score: 39%
  Confidence: 90%
  Explanation: "Garbage collection issue, can be scheduled"
```

### Example 4: HIGH Priority (No Image)
```
Input:
  - Category: Drainage
  - Location: Near School
  - Urgency: High
  - Image: No

Calculation:
  L = 1.0 × 0.40 = 0.40
  S = 0.8 × 0.30 = 0.24
  U = 1.0 × 0.20 = 0.20
  E = 0.5 × 0.10 = 0.05
  ─────────────────────
  Score = 0.89

Output:
  Priority: HIGH 🔴
  Score: 89%
  Confidence: 85%
  Explanation: "Drainage near school is health hazard, needs urgent action"
```

---

## 8. Explainability Output

For each complaint, the system generates a human-readable breakdown:

```
╔══════════════════════════════════════════════════════════╗
║  PRIORITY ANALYSIS REPORT                                ║
╠══════════════════════════════════════════════════════════╣
║  Overall Priority: HIGH (Score: 89%)                     ║
║  Confidence Level: 85%                                   ║
╠══════════════════════════════════════════════════════════╣
║  Contribution Breakdown:                                 ║
║  ┌─────────────────────────────────────────────┐         ║
║  │ Location (Near School)    : 40% × 1.0 = 40% │         ║
║  │ Severity (Drainage)       : 30% × 0.8 = 24% │         ║
║  │ User Urgency (High)       : 20% × 1.0 = 20% │         ║
║  │ Evidence (No Image)       : 10% × 0.5 =  5% │         ║
║  └─────────────────────────────────────────────┘         ║
║  Total Score: 89/100                                     ║
╚══════════════════════════════════════════════════════════╝
```

---

## 9. Why This Approach?

| Criteria | Our Solution |
|----------|--------------|
| **Transparency** | Every calculation step is visible |
| **Fairness** | Consistent rules applied to all |
| **Adjustability** | Weights can be tuned by authorities |
| **Speed** | O(1) computation, instant results |
| **No Training Data** | Works immediately, no ML pipeline |
| **Auditability** | Complete decision trail for each complaint |

---

## 10. Implementation Reference

The actual implementation is in:
- **Backend**: `backend/priority_engine.py`
- **Frontend Preview**: `frontend/citizen/dashboard.html` (real-time calculation)

---

*This module ensures civic authorities can transparently prioritize issues while citizens understand how their complaints are evaluated.*

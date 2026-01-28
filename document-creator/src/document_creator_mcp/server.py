"""Document Creator MCP Server - Generate professional business documents."""

import json
import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP("Document Creator MCP Server")

# Document templates
DOCUMENT_TYPES = {
    "strategy_memo": {
        "name": "Strategy Memo",
        "purpose": "Drive internal decision",
        "sections": ["Executive Summary", "Background", "Analysis", "Recommendation", "Next Steps"],
        "typical_length": "2-4 pages"
    },
    "executive_brief": {
        "name": "Executive Brief",
        "purpose": "One-page decision document",
        "sections": ["Bottom Line", "Context", "Options", "Recommendation", "Ask"],
        "typical_length": "1 page"
    },
    "loi": {
        "name": "Letter of Intent",
        "purpose": "Non-binding intent to negotiate",
        "sections": ["Introduction", "Scope", "Terms", "Timeline", "Confidentiality", "Signatures"],
        "typical_length": "2-3 pages"
    },
    "business_case": {
        "name": "Business Case",
        "purpose": "Justify investment",
        "sections": ["Executive Summary", "Opportunity", "Financial Analysis", "Risks", "Recommendation", "Ask"],
        "typical_length": "3-5 pages"
    },
    "meeting_prep": {
        "name": "Meeting Prep Document",
        "purpose": "Brief before important meeting",
        "sections": ["Meeting Objective", "Key Messages", "Attendees", "Questions to Ask", "Desired Outcomes"],
        "typical_length": "1 page"
    },
    "partnership_framework": {
        "name": "Partnership Framework",
        "purpose": "Structure external discussions",
        "sections": ["Shared Vision", "Proposed Structure", "Value Exchange", "Timeline", "Next Steps"],
        "typical_length": "2-3 pages"
    }
}

# Style guidelines
BANNED_VOCABULARY = [
    "robust", "seamless", "leverage", "utilize", "comprehensive", "multifaceted",
    "facilitate", "nuanced", "cutting-edge", "paramount", "moreover", "furthermore",
    "synergy", "optimize", "streamline", "holistic", "stakeholder", "actionable", "impactful"
]

BANNED_PHRASES = [
    "In conclusion", "Overall", "To summarize", "It's important to note",
    "At the end of the day", "Moving forward", "Best practices"
]

# Typography spec (for docx generation)
TYPOGRAPHY = {
    "title": {"size": 14, "bold": True},
    "heading1": {"size": 13, "bold": True},
    "heading2": {"size": 12, "bold": True},
    "body": {"size": 12, "bold": False},
    "caption": {"size": 10, "bold": False}
}


@mcp.tool()
def list_document_types() -> str:
    """List all available document templates with their purposes."""
    docs = []
    for key, doc in DOCUMENT_TYPES.items():
        docs.append({
            "type": key,
            "name": doc["name"],
            "purpose": doc["purpose"],
            "sections": doc["sections"],
            "typical_length": doc["typical_length"]
        })

    return json.dumps({"document_types": docs}, indent=2)


@mcp.tool()
def get_document_template(doc_type: str) -> str:
    """
    Get the template structure for a document type.

    Args:
        doc_type: Document type (strategy_memo, executive_brief, loi, business_case, meeting_prep, partnership_framework)
    """
    if doc_type not in DOCUMENT_TYPES:
        return json.dumps({
            "error": f"Unknown document type: {doc_type}",
            "available": list(DOCUMENT_TYPES.keys())
        })

    template = DOCUMENT_TYPES[doc_type]

    # Generate section prompts
    section_guidance = {
        "Executive Summary": "2-3 sentences. Lead with the recommendation. State the key ask.",
        "Bottom Line": "One sentence. What do you need the reader to do?",
        "Background": "Context the reader needs. Keep it brief. Only include what's necessary for the decision.",
        "Context": "Why are we here? What prompted this?",
        "Analysis": "Data and reasoning. Use tables for comparisons. Cite sources.",
        "Options": "List alternatives considered. Brief pros/cons for each.",
        "Recommendation": "Clear, specific, defensible. State what you recommend and why.",
        "Next Steps": "Numbered list. Who does what by when.",
        "Ask": "Specific request. What do you need from the reader?",
        "Introduction": "Who is entering into this agreement and why.",
        "Scope": "What this covers and what it doesn't.",
        "Terms": "Key terms being proposed. Non-binding.",
        "Timeline": "Key milestones and dates.",
        "Confidentiality": "Standard confidentiality language.",
        "Opportunity": "What's the business opportunity? Size it.",
        "Financial Analysis": "Numbers. ROI, costs, timeline to value.",
        "Risks": "What could go wrong? How will you mitigate?",
        "Meeting Objective": "One sentence. What must this meeting accomplish?",
        "Key Messages": "3-5 bullets. What are you communicating?",
        "Attendees": "Who will be there? What do they care about?",
        "Questions to Ask": "What information do you need from them?",
        "Desired Outcomes": "What does success look like?",
        "Shared Vision": "What are we trying to achieve together?",
        "Proposed Structure": "How would this partnership work?",
        "Value Exchange": "What does each party bring and get?"
    }

    sections = []
    for section in template["sections"]:
        sections.append({
            "name": section,
            "guidance": section_guidance.get(section, "Complete this section.")
        })

    return json.dumps({
        "document_type": doc_type,
        "name": template["name"],
        "purpose": template["purpose"],
        "typical_length": template["typical_length"],
        "sections": sections,
        "style_notes": {
            "font": "Helvetica 12pt",
            "avoid": BANNED_VOCABULARY[:5] + ["...and other corporate buzzwords"],
            "tone": "Direct, specific, evidence-based. Write like a person, not a committee."
        }
    }, indent=2)


@mcp.tool()
def generate_document_outline(
    doc_type: str,
    title: str,
    context: str,
    key_points: List[str]
) -> str:
    """
    Generate a document outline with section content suggestions.

    Args:
        doc_type: Document type (strategy_memo, executive_brief, etc.)
        title: Document title
        context: Brief description of the situation
        key_points: List of key points to include
    """
    if doc_type not in DOCUMENT_TYPES:
        return json.dumps({"error": f"Unknown document type: {doc_type}"})

    template = DOCUMENT_TYPES[doc_type]

    outline = {
        "title": title,
        "type": template["name"],
        "date": datetime.now().strftime("%B %d, %Y"),
        "sections": []
    }

    for section in template["sections"]:
        section_content = {
            "heading": section,
            "suggested_content": f"[Draft content for {section} based on: {context}]",
            "include_points": [p for p in key_points if any(word in p.lower() for word in section.lower().split())] or ["Include relevant key points here"]
        }
        outline["sections"].append(section_content)

    outline["writing_checklist"] = [
        "Lead each section with the main point",
        "Use concrete numbers over vague claims",
        "Vary sentence lengths",
        "Would you say this out loud?",
        "Check for banned vocabulary"
    ]

    return json.dumps(outline, indent=2)


@mcp.tool()
def check_writing_quality(text: str) -> str:
    """
    Check text for banned vocabulary, phrases, and style issues.

    Args:
        text: Text to analyze
    """
    issues = []
    text_lower = text.lower()

    # Check banned vocabulary
    found_banned = []
    for word in BANNED_VOCABULARY:
        if word.lower() in text_lower:
            found_banned.append(word)

    if found_banned:
        issues.append({
            "type": "banned_vocabulary",
            "found": found_banned,
            "suggestion": "Replace with specific, concrete language"
        })

    # Check banned phrases
    found_phrases = []
    for phrase in BANNED_PHRASES:
        if phrase.lower() in text_lower:
            found_phrases.append(phrase)

    if found_phrases:
        issues.append({
            "type": "banned_phrases",
            "found": found_phrases,
            "suggestion": "Remove or replace with direct statement"
        })

    # Check for em dashes
    if "—" in text or " - " in text:
        issues.append({
            "type": "em_dash",
            "suggestion": "Use commas, periods, or colons instead of em dashes"
        })

    # Check sentence variety (rough check)
    sentences = text.split(".")
    if len(sentences) > 3:
        lengths = [len(s.split()) for s in sentences if s.strip()]
        if lengths and max(lengths) - min(lengths) < 5:
            issues.append({
                "type": "sentence_variety",
                "suggestion": "Vary sentence lengths more. Mix short punchy sentences with longer explanatory ones."
            })

    # Score
    score = 100 - (len(issues) * 15)
    score = max(0, score)

    return json.dumps({
        "score": score,
        "rating": "Good" if score >= 80 else "Needs work" if score >= 50 else "Rewrite",
        "issues": issues if issues else None,
        "message": "Clean writing!" if not issues else f"Found {len(issues)} style issues to address"
    }, indent=2)


@mcp.tool()
def generate_executive_brief(
    title: str,
    bottom_line: str,
    context: str,
    options: List[Dict[str, str]],
    recommendation: str,
    ask: str
) -> str:
    """
    Generate a complete executive brief document.

    Args:
        title: Document title
        bottom_line: One sentence - what do you need the reader to do?
        context: Why are we here? What prompted this?
        options: List of dicts with {option, pros, cons}
        recommendation: Your specific recommendation
        ask: What do you need from the reader?
    """
    doc = {
        "type": "Executive Brief",
        "title": title,
        "date": datetime.now().strftime("%B %d, %Y"),
        "content": {
            "bottom_line": {
                "heading": "Bottom Line",
                "content": bottom_line
            },
            "context": {
                "heading": "Context",
                "content": context
            },
            "options": {
                "heading": "Options Considered",
                "items": options
            },
            "recommendation": {
                "heading": "Recommendation",
                "content": recommendation
            },
            "ask": {
                "heading": "Ask",
                "content": ask
            }
        },
        "format_notes": "This should fit on one page. Helvetica 12pt. Clear hierarchy."
    }

    return json.dumps(doc, indent=2)


@mcp.tool()
def generate_meeting_prep(
    meeting_title: str,
    objective: str,
    attendees: List[Dict[str, str]],
    key_messages: List[str],
    questions: List[str],
    desired_outcomes: List[str]
) -> str:
    """
    Generate a meeting prep document.

    Args:
        meeting_title: What meeting this is for
        objective: One sentence - what must this meeting accomplish?
        attendees: List of dicts with {name, role, cares_about}
        key_messages: 3-5 key messages you're communicating
        questions: Questions to ask in the meeting
        desired_outcomes: What does success look like?
    """
    doc = {
        "type": "Meeting Prep",
        "title": f"Prep: {meeting_title}",
        "date": datetime.now().strftime("%B %d, %Y"),
        "content": {
            "objective": objective,
            "attendees": attendees,
            "key_messages": key_messages,
            "questions_to_ask": questions,
            "desired_outcomes": desired_outcomes
        },
        "pre_meeting_checklist": [
            "Review attendee backgrounds",
            "Prepare any materials to share",
            "Have data ready to support key messages",
            "Know your ask"
        ]
    }

    return json.dumps(doc, indent=2)


@mcp.tool()
def generate_loi_structure(
    parties: List[str],
    purpose: str,
    scope: str,
    key_terms: List[Dict[str, str]],
    timeline: List[Dict[str, str]],
    exclusivity: bool = False,
    confidentiality: bool = True
) -> str:
    """
    Generate a Letter of Intent structure.

    Args:
        parties: List of party names entering the LOI
        purpose: Purpose of the potential agreement
        scope: What this LOI covers
        key_terms: List of dicts with {term, description}
        timeline: List of dicts with {milestone, date}
        exclusivity: Whether there's an exclusivity period
        confidentiality: Whether to include confidentiality clause
    """
    doc = {
        "type": "Letter of Intent",
        "title": f"Letter of Intent - {parties[0]} and {parties[1] if len(parties) > 1 else 'Partner'}",
        "date": datetime.now().strftime("%B %d, %Y"),
        "content": {
            "introduction": {
                "parties": parties,
                "purpose": purpose,
                "non_binding_statement": "This letter sets forth the mutual intentions of the parties and is not legally binding except as expressly stated."
            },
            "scope": scope,
            "key_terms": key_terms,
            "timeline": timeline,
            "exclusivity": {
                "included": exclusivity,
                "language": "During the negotiation period, neither party shall engage in discussions with third parties regarding similar arrangements." if exclusivity else None
            },
            "confidentiality": {
                "included": confidentiality,
                "language": "Both parties agree to maintain the confidentiality of discussions and any information exchanged." if confidentiality else None
            },
            "signatures": {
                "note": "Signature blocks for authorized representatives of each party"
            }
        },
        "legal_note": "This is a template structure. Have legal counsel review before sending."
    }

    return json.dumps(doc, indent=2)


@mcp.tool()
def get_style_guide() -> str:
    """Get the complete writing style guide for documents."""
    return json.dumps({
        "typography": TYPOGRAPHY,
        "banned_vocabulary": BANNED_VOCABULARY,
        "banned_phrases": BANNED_PHRASES,
        "writing_principles": [
            "Lead with the point, not the wind-up",
            "Use concrete numbers over vague claims",
            "State recommendations clearly and specifically",
            "Vary sentence rhythm - mix short and long",
            "Write like a person, not a committee",
            "If you wouldn't say it out loud, don't write it"
        ],
        "document_principles": [
            "Design serves communication. Every formatting choice must aid comprehension.",
            "A focused 3-page memo beats an exhaustive 15-page deck.",
            "Only include sections that serve the core purpose."
        ],
        "formatting": {
            "font": "Helvetica",
            "body_size": "12pt",
            "page_size": "US Letter (8.5\" x 11\")",
            "margins": "1 inch"
        }
    }, indent=2)


def main():
    """Main entry point for the server."""
    logger.info("Starting Document Creator MCP Server...")
    mcp.run()


app = mcp

if __name__ == "__main__":
    main()

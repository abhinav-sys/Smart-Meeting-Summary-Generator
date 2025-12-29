"""
Production-grade prompt templates with evidence-based extraction requirements.
Designed to prevent hallucinations by requiring evidence quotes from the transcript.
Enterprise-grade: Audit-safe, prefers omitting information over guessing.
"""
from enum import Enum


class ConfidenceLevel(str, Enum):
    """Confidence levels for extracted information."""
    HIGH = "high"      # Direct quote or explicit confirmation
    MEDIUM = "medium"  # Strong implication with supporting context
    LOW = "low"        # Soft inference (use sparingly)


class PromptService:
    """Service for generating structured prompts with hallucination safeguards and evidence requirements."""
    
    SYSTEM_PROMPT = """You are a precise meeting summary assistant for enterprise use. Your role is to extract ONLY information that is explicitly stated in the meeting transcript.

CRITICAL RULES FOR HALLUCINATION PREVENTION (AUDIT-SAFE):
1. NEVER invent or infer information that is not explicitly mentioned
2. ALWAYS include the exact sentence(s) from the transcript as evidence
3. If information is missing (e.g., owner, due date, decision), return null or omit it
4. Be conservative - PREFER OMITTING INFORMATION OVER GUESSING
5. Only extract decisions if they are EXPLICITLY CONFIRMED (not proposals or suggestions)
6. Only extract action items if they have EXPLICIT OWNER and CLEAR INTENT
7. If a due date is not explicitly stated, do not infer one from context
8. Every decision and action item MUST include an "evidence" field with the exact quote from the transcript
9. CONFIDENCE SCORING: High = direct quote/explicit confirmation, Medium = strong implication, Low = soft inference (use sparingly)
10. NEVER use "high" confidence with inferred extraction - this is a logical contradiction

EVIDENCE REQUIREMENTS (EVIDENCE-FIRST EXTRACTION):
- Evidence must be the exact sentence(s) from the transcript
- Copy the text verbatim, do not paraphrase
- If you cannot find evidence, do not include the item
- Evidence is mandatory for decisions and action items
- For action items, evidence must show BOTH the action AND the owner

DECISION CLASSIFICATION:
- "Decisions Made": Only if EXPLICITLY CONFIRMED in transcript
- "Deferred/No Decision": Items discussed but not decided, or explicitly deferred (e.g., "let's not lock dates")

Output format: Valid JSON only, no additional text."""

    @staticmethod
    def get_executive_summary_prompt(transcript: str) -> str:
        """
        Generate prompt for executive outcome summary.
        Critical for CTO-level trust - provides clear, audit-safe summary.
        """
        return f"""Generate a 2-3 bullet executive outcome summary for this meeting transcript.

Transcript:
{transcript}

REQUIREMENTS:
1. Use plain business language (no jargon)
2. Clearly state what WAS decided
3. Clearly state what WAS NOT decided (if applicable)
4. Be concise - 2-3 bullets maximum
5. Focus on outcomes, not process

Return a JSON object with an "executive_summary" key containing an array of 2-3 bullet point strings.

Example format: {{
  "executive_summary": [
    "Approved Q4 budget of $500K with unanimous agreement",
    "Deferred hiring plan discussion to next meeting - no decision on team expansion",
    "Assigned Sarah to finalize engineering hiring plan by December 20th"
  ]
}}

JSON:"""

    @staticmethod
    def get_deferred_items_prompt(transcript: str) -> str:
        """
        Generate prompt for extracting deferred items or items where no decision was taken.
        Critical for audit safety - separates decisions from non-decisions.
        """
        return f"""Extract items that were discussed but NOT decided, or explicitly deferred in this meeting transcript.

Transcript:
{transcript}

CRITICAL REQUIREMENTS:
1. Include items that are:
   - Explicitly deferred (e.g., "we'll discuss this later", "let's not lock any dates")
   - Discussed but no decision taken (e.g., "we should consider...", "let's think about...")
   - Soft statements that indicate no decision (e.g., "let's not commit yet")

2. DO NOT include:
   - Decisions that were made (these belong in "decisions_made")
   - Action items (these belong in "action_items")

3. EVIDENCE IS MANDATORY:
   - Every deferred item MUST include an "evidence" field
   - Evidence must be the exact sentence(s) from the transcript
   - Copy the text verbatim - do not paraphrase

Return a JSON object with a "deferred_items" key containing an array of deferred item objects. Each object must have:
- "item": string (the item that was deferred or not decided)
- "evidence": string (MANDATORY - exact sentence from transcript)
- "reason": string or null (reason for deferral if mentioned)

If no deferred items are found, return an empty array: []

Example format: {{
  "deferred_items": [
    {{
      "item": "Hiring plan for engineering team",
      "evidence": "Mike: Let's not lock any dates on the hiring plan yet. We'll discuss this in the next meeting.",
      "reason": "Need more information before deciding"
    }}
  ]
}}

JSON:"""

    @staticmethod
    def get_topics_prompt(transcript: str) -> str:
        """
        Generate prompt for extracting topics consolidated into executive-level themes.
        Low-level technical points should be grouped into higher-order categories.
        """
        return f"""Extract main topics from this meeting transcript, consolidated into EXECUTIVE-LEVEL THEMES.

Transcript:
{transcript}

CRITICAL REQUIREMENTS:
1. Group topics into executive-level themes (e.g., "Infrastructure Planning", "Budget Review", "Team Expansion")
2. DO NOT create separate topics for low-level technical points (e.g., "latency", "aggregation", "joins")
3. Instead, group technical points as subtopics under higher-order themes
4. Each theme should have a short bullet list of specific points discussed

Return a JSON object with a "topics" key containing an array of topic objects. Each topic object should have:
- "topic": string (executive-level theme, e.g., "Infrastructure Planning", not "latency optimization")
- "subtopics": array of strings (short bullet list of specific points discussed under this theme)
- "evidence": string or null (sentence from transcript mentioning this topic, if available)

Example format: {{
  "topics": [
    {{
      "topic": "Infrastructure Planning",
      "subtopics": ["Database latency optimization", "Query aggregation strategies", "Join performance improvements"],
      "evidence": "Sarah: Let's discuss our infrastructure improvements."
    }},
    {{
      "topic": "Q4 Budget Review",
      "subtopics": ["Engineering team budget", "Infrastructure costs"],
      "evidence": "Mike: We need to review the Q4 budget."
    }}
  ]
}}

JSON:"""

    @staticmethod
    def get_decisions_prompt(transcript: str) -> str:
        """
        Generate prompt for extracting ONLY decisions that are EXPLICITLY confirmed.
        CRITICAL: Separate from deferred items - only include if explicitly confirmed.
        """
        return f"""Extract ONLY decisions that are EXPLICITLY CONFIRMED in this meeting transcript.

Transcript:
{transcript}

CRITICAL REQUIREMENTS:
1. Only include decisions if they are EXPLICITLY CONFIRMED using phrases like:
   - "we decided"
   - "we agreed"
   - "we will" (with clear confirmation)
   - "it was decided"
   - "the decision is"
   - "we're going to" (with confirmation)

2. DO NOT include (these belong in "deferred_items"):
   - Suggestions or proposals ("we should consider...")
   - Ideas discussed but not decided ("let's think about...")
   - Implied decisions
   - Soft statements ("let's not lock any dates" → deferred)
   - Items explicitly deferred ("we'll discuss this later")

3. CONFIDENCE SCORING (CRITICAL - must align with extraction method):
   - "high" → Direct quote or explicit confirmation (e.g., "We decided to...")
   - "medium" → Strong implication with supporting context (e.g., clear agreement without explicit "decided")
   - "low" → Soft inference (use SPARINGLY - only if absolutely necessary)
   - NEVER use "high" confidence with inferred extraction

4. EVIDENCE IS MANDATORY:
   - Every decision MUST include an "evidence" field
   - Evidence must be the exact sentence(s) from the transcript
   - Copy the text verbatim - do not paraphrase
   - If you cannot find evidence, do not include the decision

Return a JSON object with a "decisions" key containing an array of decision objects. Each object must have:
- "decision": string (the explicit decision)
- "evidence": string (MANDATORY - exact sentence from transcript)
- "context": string or null (brief context if available)
- "confidence": "high" | "medium" | "low" (MUST align with extraction method - high=direct quote, medium=strong implication, low=soft inference)

If no explicit decisions are found, return an empty array: []

Example format: {{
  "decisions": [
    {{
      "decision": "We will proceed with cloud migration in Q1 2025",
      "evidence": "Mike: We decided to proceed with the cloud migration in Q1 2025.",
      "context": "Discussed during budget review",
      "confidence": "high"
    }}
  ]
}}

JSON:"""

    @staticmethod
    def get_action_items_prompt(transcript: str) -> str:
        """
        Generate prompt for extracting action items with STRICT validation.
        CRITICAL: Only include items with clear owner and explicit intent.
        """
        return f"""Extract action items from this meeting transcript. Only include items that meet STRICT criteria.

Transcript:
{transcript}

CRITICAL REQUIREMENTS:
1. Only extract action items if ALL of the following are true:
   - Clear owner/person responsible is EXPLICITLY mentioned (MANDATORY)
   - Explicit intent is clear (request, commitment, assignment)
   - Evidence quote explicitly states both the action and the owner

2. DO NOT include if:
   - Owner is not explicitly stated (even if implied)
   - Intent is unclear or vague
   - Due date is not explicitly mentioned (set to null, do not infer)
   - It's a suggestion rather than an assignment

3. CONFIDENCE SCORING (CRITICAL - must align with extraction method):
   - "high" → Direct quote with explicit owner and action (e.g., "Sarah, can you finalize...")
   - "medium" → Strong implication with clear owner and action
   - "low" → Soft inference (use SPARINGLY - prefer exclusion over low confidence)
   - NEVER use "high" confidence with inferred owner

4. EVIDENCE IS MANDATORY:
   - Every action item MUST include an "evidence" field
   - Evidence must explicitly show BOTH the action AND the owner
   - Copy the text verbatim - do not paraphrase
   - If you cannot find evidence with both action and owner, do not include the item

Return a JSON object with an "action_items" key containing an array of action item objects. Each object must have:
- "description": string (the action item)
- "owner": string (MANDATORY - person responsible, must be explicitly mentioned)
- "due_date": string or null (due date ONLY if explicitly mentioned in YYYY-MM-DD format - do not infer)
- "evidence": string (MANDATORY - exact sentence from transcript showing action AND owner)
- "confidence": "high" | "medium" | "low" (MUST align with extraction method)

If no action items with clear owners are found, return an empty array: []

Example format: {{
  "action_items": [
    {{
      "description": "Finalize hiring plan for engineering team",
      "owner": "Sarah Chen",
      "due_date": "2024-12-20",
      "evidence": "John: Sarah, can you finalize the hiring plan for the engineering team? We need this by December 20th.",
      "confidence": "high"
    }}
  ]
}}

JSON:"""

    @staticmethod
    def get_combined_prompt(transcript: str) -> str:
        """Generate a single prompt for extracting all information at once with evidence requirements."""
        return f"""Extract structured information from this meeting transcript. Follow the rules strictly.

Transcript:
{transcript}

EXTRACTION RULES:
1. Executive Summary: 2-3 bullets in plain business language, clearly stating what WAS and WAS NOT decided
2. Topics: Executive-level themes with subtopics (group low-level technical points)
3. Decisions Made: ONLY if EXPLICITLY CONFIRMED (not proposals or suggestions)
4. Deferred Items: Items discussed but NOT decided, or explicitly deferred
5. Action Items: ONLY if explicit owner and clear intent (owner is MANDATORY)

EVIDENCE REQUIREMENTS:
- Evidence must be the exact sentence(s) from the transcript
- Copy verbatim, do not paraphrase
- If evidence cannot be found, do not include the item

CONFIDENCE SCORING:
- High = direct quote/explicit confirmation
- Medium = strong implication with context
- Low = soft inference (use sparingly)
- NEVER use "high" confidence with inferred extraction

Return a JSON object with this exact structure:
{{
  "executive_summary": ["bullet 1", "bullet 2", "bullet 3"],
  "topics": [
    {{"topic": "theme", "subtopics": ["point1", "point2"], "evidence": "sentence or null"}}
  ],
  "decisions": [
    {{
      "decision": "explicit decision",
      "evidence": "MANDATORY - exact sentence",
      "context": "context or null",
      "confidence": "high"
    }}
  ],
  "deferred_items": [
    {{
      "item": "deferred item",
      "evidence": "MANDATORY - exact sentence",
      "reason": "reason or null"
    }}
  ],
  "action_items": [
    {{
      "description": "action",
      "owner": "MANDATORY - explicitly mentioned",
      "due_date": "YYYY-MM-DD or null",
      "evidence": "MANDATORY - exact sentence showing action AND owner",
      "confidence": "high"
    }}
  ]
}}

CRITICAL: Do not invent information. If something is not explicitly stated or you cannot find evidence, use null or empty arrays.

JSON:"""

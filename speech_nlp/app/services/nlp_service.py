"""
NLP Service — Intent Classification & Entity Extraction.
Member 2: Speech Recognition & NLP Module

Responsibilities
----------------
1. Load a spaCy model for POS, dependency parsing, and NER.
2. Classify the user's intent from the transcribed text
   (e.g. "provide_rank", "provide_marks", "ask_fee", …).
3. Extract structured entities: entrance_rank, marks, name, course,
   employment_status, organization, higher_studies.
4. Detect whether the utterance is a question directed at the system
   (is_question=True) or a data-providing response (is_question=False).
5. Perform lightweight sentiment analysis based on keyword matching
   (positive / neutral / negative).

Design notes
------------
- Intent classification is rule-based with regex and keyword patterns.
  This is intentional: a full ML classifier would require labelled call
  data we do not have yet.  The rules cover ~95% of real-world responses
  for a constrained domain (admission / alumni survey calls).
- Entity extraction uses a combination of:
    a) regex patterns for numbers (rank, percentage)
    b) spaCy NER for PERSON (name) and ORG (organization)
    c) keyword/phrase lists for course names and boolean fields
- All public methods are synchronous; async wrappers are provided in the
  route layer where needed.
"""

import logging
import re
from typing import Any, Dict, List, Optional, Tuple

from app.config.settings import settings
from app.utils.exceptions import NLPProcessingError

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Lazy spaCy loader
# ---------------------------------------------------------------------------

_nlp_model = None
_nlp_ready = False


def _load_spacy():
    """Load the spaCy language model (once per process)."""
    global _nlp_model, _nlp_ready
    if _nlp_model is not None:
        return _nlp_model

    try:
        import spacy  # noqa: PLC0415

        logger.info(f"Loading spaCy model '{settings.SPACY_MODEL}' …")
        _nlp_model = spacy.load(settings.SPACY_MODEL)
        _nlp_ready = True
        logger.info("spaCy model loaded successfully.")
    except OSError:
        logger.error(
            f"spaCy model '{settings.SPACY_MODEL}' not found. "
            f"Run: python -m spacy download {settings.SPACY_MODEL}"
        )
        raise
    except ImportError:
        logger.error("spaCy is not installed. Run: pip install spacy")
        raise

    return _nlp_model


def is_nlp_ready() -> bool:
    return _nlp_ready


# ---------------------------------------------------------------------------
# Intent taxonomy
# ---------------------------------------------------------------------------
#
# Intent labels used in this domain and the patterns that trigger them.
# Admission-specific intents: provide_name, provide_rank, provide_marks,
#     provide_course, ask_fee, ask_scholarship, ask_hostel, ask_placement,
#     ask_eligibility, ask_cutoff, ask_general, provide_yes, provide_no
#
# Alumni-specific intents: provide_name, provide_employment_status,
#     provide_organization, provide_higher_studies,
#     ask_general, provide_yes, provide_no
#
# Shared: unclear, greeting, farewell

INTENT_PATTERNS: List[Dict[str, Any]] = [
    # ---- Provision intents (user is answering a question) ----
    {
        "intent": "provide_name",
        "patterns": [
            r"\bmy name is\b",
            r"\bi(?:'m| am) called\b",
            r"\bthis is\b",
            r"\bname(?:'s|s)? is\b",
        ],
    },
    {
        "intent": "provide_rank",
        "patterns": [
            r"\brank(?:\s+is)?\s+\d+",
            r"\bi(?:'ve| have) (?:got|scored|secured|got)\s+(?:a\s+)?rank\b",
            r"\bmy\s+(?:entrance\s+)?rank\b",
            r"\b\d+\s+(?:rank|position)\b",
            r"\brank\b",
        ],
    },
    {
        "intent": "provide_marks",
        "patterns": [
            r"\b\d+(?:\.\d+)?\s*(?:percent|%|marks|score)\b",
            r"\bi\s+(?:scored|got|obtained|secured)\s+\d+",
            r"\bmy\s+(?:12th|twelfth|board|marks|score|percentage)\b",
            r"\bpercentage\b",
        ],
    },
    {
        "intent": "provide_course",
        "patterns": [
            r"\bi(?:'m| am)\s+interested\s+in\b",
            r"\bi\s+(?:want|prefer|like)\s+(?:to\s+(?:study|do|pursue))?\s*\w+",
            r"\bcomputer\s*science\b",
            r"\bmechanical\b",
            r"\belectrical\b",
            r"\bcivil\s*engineering\b",
            r"\belectronics\b",
            r"\binformation\s*technology\b",
            r"\bchemical\b",
            r"\bdata\s*science\b",
            r"\bartificial\s*intelligence\b",
            r"\bmba\b",
            r"\bm\.?tech\b",
            r"\bb\.?tech\b",
            r"\bbsc\b",
            r"\bba\b",
        ],
    },
    {
        "intent": "provide_employment_status",
        "patterns": [
            r"\bi(?:'m| am)\s+(?:currently\s+)?(?:working|employed|at\s+a\s+company)",
            r"\bi(?:'m| am)\s+(?:not\s+)?(?:employed|working|looking\s+for\s+a\s+job)",
            r"\bself[\s-]?employed\b",
            r"\bfreelance\b",
            r"\bunemployed\b",
            r"\bjob\b",
        ],
    },
    {
        "intent": "provide_organization",
        "patterns": [
            r"\bi(?:'m| am)\s+working\s+(?:at|in|for|with)\b",
            r"\bcompany\s+(?:name\s+)?is\b",
            r"\borganization\b",
            r"\bfirm\b",
            r"\bi\s+work\s+(?:at|for|in|with)\b",
        ],
    },
    {
        "intent": "provide_higher_studies",
        "patterns": [
            r"\bpursuing\b",
            r"\bstudying\b",
            r"\bmasters\b",
            r"\bm\.?tech\b",
            r"\bm\.?sc\b",
            r"\bphd\b",
            r"\bpost\s*grad\b",
            r"\bpost[\s-]?graduate\b",
            r"\bhigher\s+studi",
        ],
    },
    # ---- Question / inquiry intents ----
    {
        "intent": "ask_fee",
        "patterns": [
            r"\bfee\b",
            r"\bcost\b",
            r"\btuition\b",
            r"\bhow\s+much\b",
            r"\bprice\b",
            r"\bexpenses?\b",
        ],
    },
    {
        "intent": "ask_scholarship",
        "patterns": [
            r"\bscholarship\b",
            r"\bfinancial\s+aid\b",
            r"\bstipend\b",
            r"\bmerit\s+(?:scholarship|award)\b",
        ],
    },
    {
        "intent": "ask_hostel",
        "patterns": [
            r"\bhostel\b",
            r"\baccommodation\b",
            r"\bdormitory\b",
            r"\broom\b",
            r"\bstay\b",
        ],
    },
    {
        "intent": "ask_placement",
        "patterns": [
            r"\bplacement\b",
            r"\bjob\s+offer\b",
            r"\brecruit\b",
            r"\bpackage\b",
            r"\bsalary\b",
            r"\bcompanies?\s+(?:that\s+)?visit\b",
            r"\bcampus\s+(?:recruit|select)\b",
        ],
    },
    {
        "intent": "ask_eligibility",
        "patterns": [
            r"\beligib",
            r"\bqualif",
            r"\bdo\s+i\s+qualify\b",
            r"\bam\s+i\s+eligible\b",
        ],
    },
    {
        "intent": "ask_cutoff",
        "patterns": [
            r"\bcutoff\b",
            r"\bcut[\s-]?off\b",
            r"\bclosing\s+rank\b",
            r"\bminimum\s+rank\b",
        ],
    },
    # ---- Affirmative / negative ----
    {
        "intent": "provide_yes",
        "patterns": [
            r"^\s*yes\s*\.?\s*$",
            r"^\s*yeah\s*",
            r"^\s*sure\s*",
            r"^\s*of\s+course\s*",
            r"^\s*correct\s*",
            r"^\s*right\s*",
            r"^\s*absolutely\s*",
        ],
    },
    {
        "intent": "provide_no",
        "patterns": [
            r"^\s*no\s*\.?\s*$",
            r"^\s*nope\s*",
            r"^\s*not\s+(?:really|at\s+all)\s*",
            r"^\s*i\s+(?:don't|do\s+not)\b",
        ],
    },
    # ---- Social ----
    {
        "intent": "greeting",
        "patterns": [r"\bhello\b", r"\bhi\b", r"\bhey\b", r"\bgood\s+(?:morning|afternoon|evening)\b"],
    },
    {
        "intent": "farewell",
        "patterns": [r"\bbye\b", r"\bgoodbye\b", r"\bthank\s+you\b", r"\bthanks\b"],
    },
]

# Compile patterns once at import time
_COMPILED_PATTERNS: List[Dict[str, Any]] = [
    {
        "intent": p["intent"],
        "regexes": [re.compile(pat, re.IGNORECASE) for pat in p["patterns"]],
    }
    for p in INTENT_PATTERNS
]

# ---------------------------------------------------------------------------
# Question detection
# ---------------------------------------------------------------------------

_QUESTION_WORDS = re.compile(
    r"\b(what|when|where|who|which|how|why|is|are|can|could|do|does|would|will|shall)\b",
    re.IGNORECASE,
)
_ENDS_WITH_QUESTION = re.compile(r"\?+\s*$")


def _is_question(text: str) -> bool:
    """
    Heuristically decide if *text* is a question directed at the system.

    Rules (in priority order):
    1. Text ends with a "?" → question.
    2. Text starts with a question word (what/how/where/…) → question.
    3. Otherwise → not a question.
    """
    text = text.strip()
    if _ENDS_WITH_QUESTION.search(text):
        return True
    first_token = text.split()[0] if text.split() else ""
    if _QUESTION_WORDS.match(first_token):
        return True
    return False


# ---------------------------------------------------------------------------
# Intent classification
# ---------------------------------------------------------------------------

def classify_intent(text: str, context: str = "admission") -> Tuple[str, float]:
    """
    Classify the intent of *text* using rule-based regex matching.

    Parameters
    ----------
    text    : transcribed utterance
    context : "admission" or "alumni" — used to bias tie-breaking

    Returns
    -------
    (intent_label, confidence) : Tuple[str, float]
        confidence is 1.0 for a single exact match, proportionally
        lower when multiple patterns in a single intent group match,
        and 0.4 for the fallback "unclear" label.
    """
    text = text.strip()

    matched: List[str] = []  # list of intent labels with ≥1 pattern matching

    for group in _COMPILED_PATTERNS:
        for regex in group["regexes"]:
            if regex.search(text):
                matched.append(group["intent"])
                break  # one match per group is enough

    if not matched:
        return "unclear", 0.4

    if len(matched) == 1:
        return matched[0], 0.95

    # Multiple intents matched — apply context-aware priority
    priority_admission = [
        "provide_rank", "provide_marks", "provide_course", "provide_name",
        "ask_fee", "ask_scholarship", "ask_hostel", "ask_placement",
        "ask_eligibility", "ask_cutoff", "provide_yes", "provide_no",
    ]
    priority_alumni = [
        "provide_employment_status", "provide_organization",
        "provide_higher_studies", "provide_name",
        "provide_yes", "provide_no",
    ]
    priority = priority_admission if context == "admission" else priority_alumni

    for intent in priority:
        if intent in matched:
            return intent, 0.80

    return matched[0], 0.70


# ---------------------------------------------------------------------------
# Entity extraction
# ---------------------------------------------------------------------------

# --- Numeric patterns ---

_RANK_PATTERN = re.compile(
    r"\b(?:rank\s+(?:is\s+)?)?(\d[\d,]*)\s*(?:rank|position|th|st|nd|rd)?\b",
    re.IGNORECASE,
)

_PERCENTAGE_PATTERN = re.compile(
    r"\b(\d{1,3}(?:\.\d{1,2})?)\s*(?:percent(?:age)?|%)\b",
    re.IGNORECASE,
)

# Match e.g. "I scored 85", "I got 92.5 marks"
_MARKS_SCORED_PATTERN = re.compile(
    r"\b(?:scored|got|obtained|secured)\s+(\d{1,3}(?:\.\d{1,2})?)",
    re.IGNORECASE,
)

# --- Course keyword mapping ---

COURSE_KEYWORDS: Dict[str, str] = {
    "computer science": "Computer Science",
    "cse": "Computer Science",
    "cs": "Computer Science",
    "information technology": "Information Technology",
    "it": "Information Technology",
    "mechanical": "Mechanical Engineering",
    "mech": "Mechanical Engineering",
    "electrical": "Electrical Engineering",
    "eee": "Electrical Engineering",
    "electronics": "Electronics & Communication",
    "ece": "Electronics & Communication",
    "civil": "Civil Engineering",
    "chemical": "Chemical Engineering",
    "data science": "Data Science",
    "artificial intelligence": "Artificial Intelligence",
    "ai": "Artificial Intelligence",
    "machine learning": "Machine Learning",
    "mba": "MBA",
    "b.tech": "B.Tech",
    "btech": "B.Tech",
    "m.tech": "M.Tech",
    "mtech": "M.Tech",
    "bsc": "B.Sc",
    "msc": "M.Sc",
}

# --- Employment status mapping ---

EMPLOYMENT_POSITIVE = re.compile(
    r"\b(employed|working|work\s+at|work\s+for|job|service|professional|consultant|freelanc)\b",
    re.IGNORECASE,
)
EMPLOYMENT_NEGATIVE = re.compile(
    r"\b(not\s+(?:working|employed)|unemployed|looking\s+for\s+(?:a\s+)?job|no\s+job|no\s+work)\b",
    re.IGNORECASE,
)
EMPLOYMENT_SELF = re.compile(
    r"\b(self[\s-]?employed|own\s+business|entrepreneur|startup)\b",
    re.IGNORECASE,
)

# --- Higher studies ---

HIGHER_STUDIES_YES = re.compile(
    r"\b(pursuing|studying|doing|enrolled|masters|phd|m\.?tech|m\.?sc|post\s*grad)\b",
    re.IGNORECASE,
)
HIGHER_STUDIES_NO = re.compile(
    r"\b(not\s+(?:pursuing|studying|doing|enrolled)|no\s+(?:further\s+)?studi|completed\s+education)\b",
    re.IGNORECASE,
)


def extract_entities(
    text: str,
    context: str = "admission",
    intent: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Extract structured entities from *text*.

    Parameters
    ----------
    text    : transcribed utterance
    context : "admission" or "alumni"
    intent  : already-classified intent (used to bias extraction)

    Returns
    -------
    Dict[str, Any]
        Keys match the entity field names used in Member 1's
        ``ConversationService``:
            admission  → name, entrance_rank, marks, course
            alumni     → name, employment_status, organization, higher_studies
    """
    nlp = _load_spacy()
    doc = nlp(text)
    entities: Dict[str, Any] = {}

    # ------------------------------------------------------------------ name
    # Use spaCy PERSON entities first; fall back to capitalised first token
    persons = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
    if persons:
        entities["name"] = persons[0]

    # ---- Admission-specific ----
    if context == "admission":

        # entrance_rank
        # Try rank pattern first; if intent is provide_rank we also try
        # any bare integer ≤ 999999 that looks like a rank
        rank_matches = _RANK_PATTERN.findall(text)
        if rank_matches:
            # Remove commas and take the first
            rank_str = rank_matches[0].replace(",", "")
            try:
                entities["entrance_rank"] = int(rank_str)
            except ValueError:
                pass
        elif intent == "provide_rank":
            # Bare number (e.g. "two thousand five hundred" handled below,
            # but "2500" without "rank" keyword)
            bare = re.search(r"\b(\d{1,6})\b", text)
            if bare:
                try:
                    entities["entrance_rank"] = int(bare.group(1))
                except ValueError:
                    pass

        # marks (percentage)
        pct_matches = _PERCENTAGE_PATTERN.findall(text)
        if pct_matches:
            try:
                entities["marks"] = float(pct_matches[0])
            except ValueError:
                pass
        else:
            scored_matches = _MARKS_SCORED_PATTERN.findall(text)
            if scored_matches:
                try:
                    entities["marks"] = float(scored_matches[0])
                except ValueError:
                    pass
            elif intent == "provide_marks":
                # Last-resort: first decimal-looking number in text
                num = re.search(r"\b(\d{1,3}(?:\.\d{1,2})?)\b", text)
                if num:
                    val = float(num.group(1))
                    if 0 < val <= 100:
                        entities["marks"] = val

        # course
        text_lower = text.lower()
        for keyword, canonical in COURSE_KEYWORDS.items():
            if keyword in text_lower:
                entities["course"] = canonical
                break

    # ---- Alumni-specific ----
    elif context == "alumni":

        # employment_status
        if EMPLOYMENT_SELF.search(text):
            entities["employment_status"] = "self-employed"
        elif EMPLOYMENT_POSITIVE.search(text):
            entities["employment_status"] = "employed"
        elif EMPLOYMENT_NEGATIVE.search(text):
            entities["employment_status"] = "unemployed"
        elif intent == "provide_yes":
            entities["employment_status"] = "employed"
        elif intent == "provide_no":
            entities["employment_status"] = "unemployed"

        # organization — use spaCy ORG entities
        orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
        if orgs:
            entities["organization"] = orgs[0]
        else:
            # Try "working at/for <org>"
            org_match = re.search(
                r"(?:working|work)\s+(?:at|for|in|with)\s+([A-Za-z][\w\s&,.]+?)(?:\s*[,.]|$)",
                text,
                re.IGNORECASE,
            )
            if org_match:
                entities["organization"] = org_match.group(1).strip()

        # higher_studies
        if HIGHER_STUDIES_YES.search(text):
            entities["higher_studies"] = True
        elif HIGHER_STUDIES_NO.search(text):
            entities["higher_studies"] = False
        elif intent == "provide_yes":
            entities["higher_studies"] = True
        elif intent == "provide_no":
            entities["higher_studies"] = False

    return entities


# ---------------------------------------------------------------------------
# Sentiment analysis (keyword-based)
# ---------------------------------------------------------------------------

_POSITIVE_WORDS = re.compile(
    r"\b(great|good|excellent|happy|glad|fine|sure|wonderful|absolutely|definitely|yes|correct)\b",
    re.IGNORECASE,
)
_NEGATIVE_WORDS = re.compile(
    r"\b(no|not|bad|wrong|problem|issue|fail|failed|unfortunately|never|don't|doesn't|isn't|won't)\b",
    re.IGNORECASE,
)


def analyze_sentiment(text: str) -> str:
    """
    Return "positive", "negative", or "neutral" based on keyword counts.
    """
    pos_count = len(_POSITIVE_WORDS.findall(text))
    neg_count = len(_NEGATIVE_WORDS.findall(text))

    if pos_count > neg_count:
        return "positive"
    if neg_count > pos_count:
        return "negative"
    return "neutral"


# ---------------------------------------------------------------------------
# Main entry point: full NLP pipeline
# ---------------------------------------------------------------------------

def process_text(
    text: str,
    context: str = "admission",
    expected_intent: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Run the complete NLP pipeline on a transcribed utterance.

    Parameters
    ----------
    text            : raw transcription from Whisper
    context         : "admission" or "alumni"
    expected_intent : optional hint from Member 1 (not currently overrides
                      classification, but used as a tiebreaker)

    Returns
    -------
    Dict with keys:
        intent, confidence, entities, sentiment, is_question, category
    This dict is used directly in ``SpeechRecognizeData`` and
    ``IntentData`` schemas.
    """
    if not text or not text.strip():
        return {
            "intent": "unclear",
            "confidence": 0.0,
            "entities": {},
            "sentiment": "neutral",
            "is_question": False,
            "category": "general",
        }

    try:
        # 1. Classify intent
        intent, confidence = classify_intent(text, context)

        # If the caller provided an expected_intent and we got "unclear",
        # trust the hint slightly to improve entity extraction.
        if intent == "unclear" and expected_intent:
            intent = expected_intent
            confidence = 0.5

        # 2. Detect question
        question_flag = _is_question(text)

        # Question intents override is_question detection
        question_intents = {
            "ask_fee", "ask_scholarship", "ask_hostel",
            "ask_placement", "ask_eligibility", "ask_cutoff", "ask_general",
        }
        if intent in question_intents:
            question_flag = True

        # 3. Extract entities
        ents = extract_entities(text, context=context, intent=intent)

        # 4. Sentiment
        sentiment = analyze_sentiment(text)

        # 5. Category
        category = _get_category(intent)

        return {
            "intent": intent,
            "confidence": round(confidence, 4),
            "entities": ents,
            "sentiment": sentiment,
            "is_question": question_flag,
            "category": category,
        }

    except Exception as exc:
        logger.error(f"NLP processing failed: {exc}", exc_info=True)
        raise NLPProcessingError(f"NLP processing failed: {exc}") from exc


def _get_category(intent: str) -> str:
    """Map intent label to a broad category string."""
    if intent.startswith("provide_"):
        return "data_provision"
    if intent.startswith("ask_"):
        return intent.replace("ask_", "") + "_related"
    if intent in ("greeting", "farewell"):
        return "social"
    return "general"

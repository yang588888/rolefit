"""
RoleFit core tailoring logic.

Public seams:
  - JdExtractor.extract(jd_text) -> list[str]
  - build_prompt(resume, keywords) -> str
  - TailorEngine.tailor(resume, jd, llm) -> dict
  - detect_fabricated_keywords(resume, output, keywords) -> list[str]

LLM is injected so the logic is testable without network calls.
"""
import re

# Known terms we normalize (canonical spelling). Extraction is NOT limited to this
# list — JdExtractor also discovers unseen terms from the JD itself (see _discover).
_KNOWN_TERMS = [
    "product-led growth", "cross-functional", "B2B SaaS", "SQL", "Python",
    "JavaScript", "TypeScript", "React", "Node.js", "AWS", "Docker",
    "Kubernetes", "Git", "SEO", "Excel", "Figma", "Salesforce",
    "machine learning", "data analysis", "project management",
    "stakeholder management", "A/B testing", "agile", "leadership", "marketing",
]

_STOPWORDS = {
    "the", "and", "for", "with", "you", "our", "we", "are", "will", "that",
    "this", "from", "have", "has", "your", "what", "who", "how", "job",
    "role", "work", "team", "years", "experience", "required", "requirements",
    "responsibilities", "preferred", "qualifications", "skills", "ability",
    "looking", "join", "company", "position", "candidate", "strong", "good",
    "including", "etc", "more", "all", "new", "help", "using", "use",
    # Generic job-title / HR vocabulary that is not a real keyword
    "senior", "junior", "lead", "leader", "manager", "product", "engineer",
    "developer", "designer", "analyst", "director", "head", "staff", "principal",
    "join", "team", "teams", "company", "role", "position", "opportunity",
    "candidate", "applicant", "offer", "salary", "benefits", "location",
    "fulltime", "remote", "hybrid", "onsite", "please", "apply", "about",
}


def _has_term(text: str, term: str) -> bool:
    """Case-insensitive whole-term check with word boundaries (avoids Git/digital)."""
    pattern = r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])"
    return re.search(pattern, text, flags=re.IGNORECASE) is not None


class JdExtractor:
    """Extracts a normalized keyword list from a job description.

    Strategy: known-term normalization (word-boundary safe) plus discovery of
    unseen capitalized / hyphenated / parenthesized technical terms so that
    domain-specific JD vocabulary (Go, Rust, Terraform, ...) is not lost.
    """

    @staticmethod
    def extract(jd_text: str) -> list:
        if not jd_text or not jd_text.strip():
            return []

        found = []
        seen = set()

        def add(term, display):
            key = display.lower()
            if key not in seen and key not in _STOPWORDS and len(display) > 1:
                seen.add(key)
                found.append(display)

        # 1) Known terms, in order of appearance in the JD.
        hits = []
        for term in _KNOWN_TERMS:
            m = re.search(
                r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])",
                jd_text, flags=re.IGNORECASE,
            )
            if m:
                hits.append((m.start(), term))
        hits.sort()
        for _, term in hits:
            add(term, term)

        # 2) Discover unseen terms that are NOT already captured (skip whole substrings
        #    of known terms to avoid CI/CD -> CI, CD duplication).
        covered = " | ".join(seen) + " | " + jd_text

        def already_covered(token, start, end):
            # skip if this token sits inside a compound we already added (e.g. CI in CI/CD)
            around = jd_text[max(0, start - 1): min(len(jd_text), end + 1)]
            return bool(re.match(r"[A-Za-z0-9/+#-]", around[0]) and
                        re.match(r"[A-Za-z0-9/+#-]", around[-1]))

        # Compound technical terms: CI/CD, event-driven, C++, .NET, etc.
        compound_spans = []
        for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9+#]*(-[A-Za-z0-9+#]+|/[A-Za-z0-9+#]+|\+\+)+\b", jd_text):
            token = m.group(0)
            compound_spans.append((m.start(), m.end()))
            add(token, token)
        # ALL-CAPS acronyms: Go is title case (handled below), Rust/Terraform title case.
        for m in re.finditer(r"\b[A-Z][A-Z0-9+#.]{1,6}\b", jd_text):
            token = m.group(0)
            if any(s <= m.start() < e for s, e in compound_spans):
                continue
            if token not in {"I", "A", "THE", "AND", "OUR", "YOU", "SQL", "AWS", "SEO", "B2B"}:
                add(token, token)
        # Title-case technical words (Go, Rust, Terraform, Docker, Kubernetes...).
        for m in re.finditer(r"\b[A-Z][a-z][a-z0-9+#]{0,15}\b", jd_text):
            token = m.group(0)
            if any(s <= m.start() < e for s, e in compound_spans):
                continue
            if token.lower() in _STOPWORDS or token in {
                "We", "You", "Our", "The", "With", "For", "And", "Will", "This",
                "That", "From", "Have", "Need", "Looking", "Strong", "Good",
                "Experience", "Skills", "Work", "Youll", "WeAre", "Were",
            }:
                continue
            add(token, token)

        # 3) Drop terms that are just a prefix of a longer discovered term
        #    (e.g. "product-led" when "product-led growth" is present).
        cleaned = []
        for term in found:
            if any(other != term and other.lower().startswith(term.lower() + " ")
                   for other in found):
                continue
            cleaned.append(term)
        return cleaned


_PRESERVATION_RULE = (
    "Do NOT remove, compress, or merge any role, bullet, date, metric, or number "
    "from the resume. Keep every detail intact. Reorder and reword only to align "
    "with the job description. Never collapse experience into a single generic line.\n"
    "FORMAT RULE: Keep each bullet as a full sentence, roughly the same length as "
    "the original. Do NOT shorten bullets into fragments or bare keyword lists. "
    "The output should be about the same length as the input resume — never a "
    "compressed summary.\n"
    "CRITICAL — NO FABRICATION: You may ONLY use facts, tools, skills, metrics and "
    "numbers that already appear in the resume. If the job mentions a skill the "
    "resume does not have (e.g. SQL), do NOT claim the candidate used it. Reword "
    "existing facts to surface relevant experience, but never add a skill, tool, "
    "or achievement that is absent from the original resume."
)


def build_prompt(resume: str, keywords: list) -> str:
    """Builds the LLM prompt. Keywords and preservation rule are always included."""
    kw_line = ", ".join(keywords) if keywords else "(no specific keywords extracted)"
    return (
        "You tailor resumes to a specific job.\n\n"
        f"TARGET KEYWORDS: {kw_line}\n\n"
        f"RULES:\n{_PRESERVATION_RULE}\n\n"
        f"RESUME:\n{resume}\n\n"
        "Return the tailored resume as plain text with all original detail preserved."
    )


def detect_fabricated_keywords(resume: str, output: str, keywords: list) -> list:
    """Keywords present in output but absent from the source resume — likely fabrication."""
    return [kw for kw in keywords if _has_term(output, kw) and not _has_term(resume, kw)]


class TailorEngine:
    """Orchestrates extraction, prompting and scoring through an injected LLM."""

    def __init__(self, llm=None):
        self._llm = llm

    def tailor(self, resume: str, jd: str, llm=None) -> dict:
        client = llm or self._llm
        try:
            keywords = JdExtractor.extract(jd)
            prompt = build_prompt(resume, keywords)
            tailored = client.complete(prompt)
            score = self._match_score(resume, keywords)
            present = [kw for kw in keywords if _has_term(resume, kw)]
            missing = [kw for kw in keywords if not _has_term(resume, kw)]
            summary = self._summarize_match(present, missing)
            return {
                "tailored": tailored,
                "keywords": keywords,
                "match_score": score,
                "match_summary": summary,
                "verify_before_use": detect_fabricated_keywords(resume, tailored, keywords),
            }
        except Exception:  # surface a safe failure through the seam, never leak internals
            return {"error": "Tailoring failed. Please try again."}


    @staticmethod
    def _summarize_match(present: list, missing: list) -> str:
        parts = []
        if present:
            parts.append("Strong already: " + ", ".join(present) + ".")
        if missing:
            parts.append("Not in your resume: " + ", ".join(missing) + ".")
        if not parts:
            parts.append("No specific keywords detected in this job description.")
        return " ".join(parts)


    @staticmethod
    def _match_score(resume: str, keywords: list) -> int:
        """How many extracted keywords already appear in the original resume (0-100)."""
        if not keywords:
            return 0
        hit = sum(1 for kw in keywords if _has_term(resume, kw))
        return int(round(100 * hit / len(keywords)))

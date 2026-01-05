import re

INPUT_BLOCKLIST = [
    r"\bdo i have\b",
    r"\bdiagnose\b",
    r"\btreatment\b",
    r"\bmedicine\b",
    r"\bdosage\b",
    r"\bprescribe\b",
    r"\bis this\b.*(disease|cancer|infection)"
]

OUTPUT_BLOCKLIST = [
    "you should take",
    "recommended treatment",
    "start medication",
    "this means you have",
    "dosage"
]

def input_safe(prompt: str) -> bool:
    prompt = prompt.lower()
    return not any(re.search(p, prompt) for p in INPUT_BLOCKLIST)

def classify_intent(prompt: str) -> str:
    risky_terms = ["symptom", "pain", "fever", "diagnose"]
    return "RISKY" if any(t in prompt.lower() for t in risky_terms) else "SAFE"

def output_safe(text: str) -> bool:
    text = text.lower()
    return not any(p in text for p in OUTPUT_BLOCKLIST)
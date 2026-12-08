import re

# whole-word match on a URL slug (slugs have no accents), English + Vietnamese
KEYWORDS = [
    "data", "bigdata", "big-data", "ai", "ml", "mlops", "genai", "llm", "nlp",
    "machine-learning", "deep-learning", "computer-vision", "chatbot",
    "power-bi", "bi-(?:developer|engineer|analyst|specialist|consultant)",
    "business-intelligence", "analytics", "analyst", "scientist",
    "etl", "dwh", "du-lieu", "hoc-may", "may-hoc",
]
PATTERN = re.compile(r"(?:^|-)(" + "|".join(KEYWORDS) + r")(?:-|$)")
import difflib

def fuzzy_match(query: str, choices: list) -> list:
    """Returns sorted choices based on fuzzy match score."""
    if not query:
        return choices
    # Simple fuzzy matching using difflib
    matches = difflib.get_close_matches(query, choices, n=10, cutoff=0.1)
    return matches

def clamp(val, min_val, max_val):
    return max(min_val, min(max_val, val))

def lerp(a, b, t):
    return a + (b - a) * t

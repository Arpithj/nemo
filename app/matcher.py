import re

COMMON_WORDS = {"a", "an", "and", "at", "has", "i", "in", "is", "it", "my", "near", "of", "on", "the", "to", "was", "with"}
MIN_SCORE = 3


def words(item):
    text = f"{item['title']} {item['description']}".lower()
    return set(re.findall(r"\w+", text)) - COMMON_WORDS


def score(item, other):
    """2 points for every shared word, 1 more if the place is the same."""
    if item["kind"] == other["kind"] or item["category"] != other["category"]:
        return 0
    same_place = item["place"].strip().lower() == other["place"].strip().lower()
    return 2 * len(words(item) & words(other)) + same_place


def find_matches(item, others, limit=3):
    scored = [(score(item, other), other) for other in others]
    scored = [pair for pair in scored if pair[0] >= MIN_SCORE]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [other for _, other in scored[:limit]]

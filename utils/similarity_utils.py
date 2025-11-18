"""
Utility class for calculating text similarity using various algorithms
"""
from typing import Set, List
import re


STOPWORDS = {"бол", "нь", "ба", "эсвэл", "юу", "гэсэн", "гэх", "талаар", "байна", "байдаг", "байх", "гээд"}


def null_or_empty(text: str) -> bool:
    """Check if text is null or empty"""
    return text is None or not text.strip()


def preprocess_text(text: str) -> str:
    """Preprocess text for similarity calculation"""
    if null_or_empty(text):
        return ""
    
    # Convert to lowercase, remove extra whitespace, remove special characters
    cleaned = re.sub(r'[^\w\s]', '', text.lower().strip())
    cleaned = re.sub(r'\s+', ' ', cleaned)
    
    # Remove stopwords
    words = cleaned.split()
    filtered_words = [word for word in words if word not in STOPWORDS and len(word) >= 2]
    
    return " ".join(filtered_words)


def is_valid_input(input_text: str) -> bool:
    """Validate input text"""
    if input_text is None:
        return False
    trimmed = input_text.strip()
    return len(trimmed) >= 2


def calculate_comprehensive_similarity(text1: str, text2: str) -> float:
    """Calculate comprehensive similarity between two texts"""
    if null_or_empty(text1) or null_or_empty(text2):
        return 0.0
    if text1 == text2:
        return 1.0
    
    # Base component scores
    exact_match_sim = calculate_exact_text_matching(text1, text2)
    keyword_sim = calculate_keyword_similarity(text1, text2)
    jaro_winkler_sim = calculate_jaro_winkler_distance(text1, text2)
    token_sim = calculate_token_similarity(text1, text2)
    
    # Adaptive weighting for short inputs
    w = get_adaptive_weights(text1)
    combined = (exact_match_sim * w[0]) + (keyword_sim * w[1]) + (jaro_winkler_sim * w[2]) + (token_sim * w[3])
    
    # Contextual boosts
    boosts = calculate_time_phrase_boost(text1, text2)
    
    final_score = combined + boosts
    return min(1.0, final_score)


def get_adaptive_weights(input_text: str) -> List[float]:
    """Get adaptive weights based on input length"""
    length = len(input_text)
    if length <= 10:
        return [0.2, 0.5, 0.2, 0.1]  # [exact, keyword, jaro, token]
    elif length <= 20:
        return [0.35, 0.4, 0.15, 0.1]
    else:
        return [0.5, 0.3, 0.15, 0.05]


def calculate_time_phrase_boost(s1: str, s2: str) -> float:
    """Calculate boost for time phrases"""
    n1 = extract_first_number(s1)
    n2 = extract_first_number(s2)
    if n1 is None or n2 is None or n1 != n2:
        return 0.0
    
    u1 = extract_time_unit(s1)
    u2 = extract_time_unit(s2)
    if null_or_empty(u1) or null_or_empty(u2):
        return 0.0
    
    if u1 == u2:
        base = 0.2 if len(s1) <= 12 else 0.1
        return base
    return 0.0


def extract_first_number(s: str) -> int:
    """Extract first number from string"""
    if null_or_empty(s):
        return None
    match = re.search(r'\d+', s)
    if match:
        try:
            return int(match.group())
        except ValueError:
            return None
    return None


def extract_time_unit(s: str) -> str:
    """Extract time unit from string"""
    if null_or_empty(s):
        return None
    text = s.lower()
    
    time_units = {
        "min": ["минут", "мин", "min", "minute", "minutes"],
        "hour": ["цаг", "hour", "hours", "hr", "h"],
        "day": ["өдөр", "udur", "day", "days", "d"],
        "month": ["сар", "sar", "month", "months", "mo"],
        "year": ["жил", "jil", "year", "years", "yr"]
    }
    
    for unit, keywords in time_units.items():
        if any(keyword in text for keyword in keywords):
            return unit
    return None


def calculate_exact_text_matching(input_text: str, target_text: str) -> float:
    """Calculate exact text matching score"""
    if null_or_empty(input_text) or null_or_empty(target_text):
        return 0.0
    
    input_lower = input_text.lower().strip()
    target_lower = target_text.lower().strip()
    
    # Exact match
    if input_lower == target_lower:
        return 1.0
    
    # Proportional substring matching
    if target_lower in input_lower:
        return min(0.95, len(target_lower) / len(input_lower))
    if input_lower in target_lower:
        return min(0.9, len(input_lower) / len(target_lower))
    
    # Word-level matching
    input_words = input_lower.split()
    target_words = target_lower.split()
    if not input_words or not target_words:
        return 0.0
    
    total_similarity = 0.0
    for input_word in input_words:
        if len(input_word) < 2:
            continue
        max_similarity = 0.0
        for target_word in target_words:
            if len(target_word) < 2:
                continue
            similarity = jaro_winkler_similarity(input_word, target_word)
            max_similarity = max(max_similarity, similarity)
        total_similarity += max_similarity
    
    word_match_score = total_similarity / len(input_words) if input_words else 0.0
    
    # Character-level matching
    char_match_score = calculate_character_matching(input_lower, target_lower)
    
    return max(word_match_score, char_match_score)


def calculate_character_matching(input_text: str, target_text: str) -> float:
    """Calculate character-level matching using bigrams"""
    if len(input_text) < 2 or len(target_text) < 2:
        if len(input_text) == 1 and len(target_text) == 1:
            return 1.0 if input_text == target_text else 0.0
        return 0.0
    
    input_bigrams = get_bigrams(input_text)
    target_bigrams = get_bigrams(target_text)
    
    intersection = len(input_bigrams & target_bigrams)
    union = len(input_bigrams | target_bigrams)
    
    return intersection / union if union > 0 else 0.0


def get_bigrams(s: str) -> Set[str]:
    """Get bigrams from string"""
    return {s[i:i+2] for i in range(len(s) - 1)}


def jaro_winkler_similarity(s1: str, s2: str) -> float:
    """Calculate Jaro-Winkler similarity"""
    if s1 is None or s2 is None:
        return 0.0
    
    s1 = s1.lower()
    s2 = s2.lower()
    
    if not s1 or not s2:
        return 0.0
    
    len1, len2 = len(s1), len(s2)
    window = max(len1, len2) // 2 - 1
    
    matched1 = [False] * len1
    matched2 = [False] * len2
    matches = []
    
    # Find matches
    for i in range(len1):
        if matched1[i]:
            continue
        start = max(0, i - window)
        end = min(len2 - 1, i + window)
        for j in range(start, end + 1):
            if not matched2[j] and s1[i] == s2[j]:
                matched1[i] = True
                matched2[j] = True
                matches.append((i, j))
                break
    
    m = len(matches)
    if m == 0:
        return 0.0
    
    # Count transpositions
    t = 0
    for k in range(m - 1):
        if matches[k][1] > matches[k + 1][1]:
            t += 1
    
    # Jaro similarity
    sim_j = (m / len1 + m / len2 + (m - t) / m) / 3.0
    
    # Common prefix length (up to 4)
    l = 0
    while l < 4 and l < len1 and l < len2 and s1[l] == s2[l]:
        l += 1
    
    # Winkler adjustment
    p = 0.1
    sim_w = sim_j + l * p * (1 - sim_j)
    
    return sim_w


def calculate_keyword_similarity(input_text: str, target_text: str) -> float:
    """Calculate keyword-based similarity"""
    if null_or_empty(input_text) or null_or_empty(target_text):
        return 0.0
    
    input_words = set(word.lower() for word in input_text.split() if len(word) >= 2)
    target_words = set(word.lower() for word in target_text.split() if len(word) >= 2)
    
    if not input_words:
        return 0.0
    
    # Count exact matches
    exact_matches = len(input_words & target_words)
    partial_matches = 0
    
    for input_word in input_words:
        for target_word in target_words:
            if input_word in target_word or target_word in input_word:
                partial_matches += 1
                break
    
    # Calculate base similarity
    exact_similarity = exact_matches / len(input_words) if input_words else 0.0
    partial_similarity = partial_matches / len(input_words) if input_words else 0.0
    
    similarity = (exact_similarity * 0.8) + (partial_similarity * 0.2)
    
    # Boost if all words found
    if exact_matches == len(input_words) and input_words:
        similarity = min(1.0, similarity + 0.3)
    
    # Word order bonus
    order_bonus = calculate_word_order_bonus(input_text.split(), target_text.split())
    similarity = min(1.0, similarity + order_bonus)
    
    return similarity


def calculate_word_order_bonus(input_words: List[str], target_words: List[str]) -> float:
    """Calculate word order bonus"""
    if len(input_words) < 2 or len(target_words) < 2:
        return 0.0
    
    order_matches = 0
    max_possible_matches = min(len(input_words) - 1, len(target_words) - 1)
    
    for i in range(len(input_words) - 1):
        pair1 = f"{input_words[i]} {input_words[i + 1]}"
        for j in range(len(target_words) - 1):
            pair2 = f"{target_words[j]} {target_words[j + 1]}"
            if pair1 == pair2:
                order_matches += 1
                break
    
    return (order_matches / max_possible_matches * 0.1) if max_possible_matches > 0 else 0.0


def calculate_jaro_winkler_distance(s1: str, s2: str) -> float:
    """Calculate Jaro-Winkler distance"""
    if s1 == s2:
        return 1.0
    
    len1, len2 = len(s1), len(s2)
    if len1 == 0 or len2 == 0:
        return 0.0
    
    match_distance = max(len1, len2) // 2 - 1
    match_distance = max(0, match_distance)
    
    s1_matches = [False] * len1
    s2_matches = [False] * len2
    
    matches = 0
    transpositions = 0
    
    # Find matches
    for i in range(len1):
        start = max(0, i - match_distance)
        end = min(i + match_distance + 1, len2)
        for j in range(start, end):
            if s2_matches[j] or s1[i] != s2[j]:
                continue
            s1_matches[i] = True
            s2_matches[j] = True
            matches += 1
            break
    
    if matches == 0:
        return 0.0
    
    # Count transpositions
    k = 0
    for i in range(len1):
        if not s1_matches[i]:
            continue
        while not s2_matches[k]:
            k += 1
        if s1[i] != s2[k]:
            transpositions += 1
        k += 1
    
    jaro = (matches / len1 + matches / len2 + (matches - transpositions / 2.0) / matches) / 3.0
    
    # Winkler modification
    prefix = 0
    for i in range(min(len1, len2, 4)):
        if s1[i] == s2[i]:
            prefix += 1
        else:
            break
    
    return jaro + (0.1 * prefix * (1.0 - jaro))


def calculate_token_similarity(s1: str, s2: str) -> float:
    """Calculate token-based similarity (Jaccard similarity)"""
    tokens1 = set(s1.split())
    tokens2 = set(s2.split())
    
    intersection = tokens1 & tokens2
    union = tokens1 | tokens2
    
    return len(intersection) / len(union) if union else 0.0


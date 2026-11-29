"""Rule-based recommendation engine for career matching.

This module implements the weighted scoring system described in the project:
- Skills Match: 40%
- Interest Alignment: 25%
- Education Relevance: 15%
- Goal/Preference Fit: 20%

Total: 100%

The engine calculates individual category scores and a final career suitability
score on a 0-100 scale.
"""

import re


def normalize_score(value, scale=100):
    """Normalize a score to the given scale (default 0-100)."""
    if isinstance(value, (int, float)):
        return max(0, min(scale, round(value, 2)))
    return 0


def calculate_skills_match(user_skills, required_skills):
    """Calculate Skills Match score (40% weight).

    Compares user's skills against required skills for a career.
    Returns a percentage 0-100.
    """
    if not required_skills:
        return 50  # Neutral score when no requirements

    user_skill_set = {s.lower().strip() for s in user_skills if s}
    required_skill_set = {s.lower().strip() for s in required_skills if s}

    if not user_skill_set:
        return 0

    # Count matching skills
    matching = user_skill_set.intersection(required_skill_set)

    if not matching:
        return 0

    # Score based on ratio of matching skills to required skills
    # Use Jaccard-like index: |intersection| / |union|
    union = user_skill_set.union(required_skill_set)
    jaccard = len(matching) / len(union) if union else 0

    # Convert to 0-100 scale, weighted toward matching ratio
    score = jaccard * 100

    return normalize_score(score)


def calculate_interest_alignment(user_interests, relevant_interests):
    """Calculate Interest Alignment score (25% weight).

    Compares user's interests against career-relevant interests.
    Returns a percentage 0-100.
    """
    if not relevant_interests:
        return 50  # Neutral score when no interests defined

    user_interest_set = {i.lower().strip() for i in user_interests if i}
    relevant_interest_set = {i.lower().strip() for i in relevant_interests if i}

    if not user_interest_set:
        return 0

    # Count matching interests
    matching = user_interest_set.intersection(relevant_interest_set)

    if not matching:
        return 0

    # Score based on ratio of matching interests to total relevant interests
    jaccard = len(matching) / len(relevant_interest_set) if relevant_interest_set else 0
    score = jaccard * 100

    return normalize_score(score)


def calculate_education_relevance(user_education, education_requirements):
    """Calculate Education Relevance score (15% weight).

    Compares user's education background against career education requirements.
    Returns a percentage 0-100.
    """
    if not education_requirements:
        return 50  # Neutral score when no requirements

    # Normalize education text for comparison
    edu_text = str(user_education).lower() if user_education else ''
    req_text = str(education_requirements).lower() if education_requirements else ''

    if not edu_text or not req_text:
        return 0

    # Check for keyword overlaps
    edu_words = set(re.findall(r'\b\w+\b', edu_text))
    req_words = set(re.findall(r'\b\w+\b', req_text))

    if not edu_words or not req_words:
        return 0

    # Count overlapping words that are meaningful
    meaningful_stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'for', 'with', 'is', 'are', 'was', 'were'}
    edu_meaningful = edu_words - meaningful_stopwords
    req_meaningful = req_words - meaningful_stopwords

    if not edu_meaningful or not req_meaningful:
        return 0

    overlap = edu_meaningful.intersection(req_meaningful)

    # Jaccard similarity on meaningful words
    union = edu_meaningful.union(req_meaningful)
    jaccard = len(overlap) / len(union) if union else 0

    score = jaccard * 100

    return normalize_score(score)


def calculate_goal_fit(user_goals, career_goals):
    """Calculate Goal/Preference Fit score (20% weight).

    Compares user's career goals against career pathway goals.
    Returns a percentage 0-100.
    """
    if not career_goals:
        return 50  # Neutral score when no goals defined

    user_goals_text = str(user_goals).lower() if user_goals else ''
    career_goals_text = str(career_goals).lower() if career_goals else ''

    if not user_goals_text or not career_goals_text:
        return 0

    # Extract key phrases/words
    user_words = set(re.findall(r'\b\w+\b', user_goals_text))
    career_words = set(re.findall(r'\b\w+\b', career_goals_text))

    meaningful_stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'for', 'with', 'is', 'are', 'was', 'were', 'to', 'of'}
    user_meaningful = user_words - meaningful_stopwords
    career_meaningful = career_words - meaningful_stopwords

    if not user_meaningful or not career_meaningful:
        return 0

    # Check for direct goal keywords
    goal_keywords = {'software', 'development', 'data', 'science', 'cyber', 'security', 'ai', 'artificial',
                     'intelligence', 'cloud', 'devops', 'mobile', 'frontend', 'backend', 'full', 'stack',
                     'analyst', 'designer', 'engineer', 'manager', 'business'}

    # Count matches with goal keywords
    user_keywords = user_meaningful.intersection(goal_keywords)
    career_keywords = career_meaningful.intersection(goal_keywords)

    if not career_keywords:
        return 0

    # Ratio of matching goal keywords
    score = (len(user_keywords) / len(career_keywords)) * 50  # Max 50 points from keyword match

    # Also check for partial phrase matches
    user_phrases = [p for p in user_goals_text.split() if len(p) > 3]
    career_phrases = [p for p in career_goals_text.split() if len(p) > 3]
    phrase_matches = sum(1 for p in user_phrases if any(p in c for c in career_phrases))

    if phrase_matches > 0:
        score = min(50, score + phrase_matches * 10)

    return normalize_score(score)


def calculate_total_score(category_scores):
    """Calculate the total weighted career suitability score.

    Weights:
    - Skills Match: 40%
    - Interest Alignment: 25%
    - Education Relevance: 15%
    - Goal/Preference Fit: 20%

    Returns total score 0-100 and breakdown.
    """
    weights = {
        'skills': 0.40,
        'interest': 0.25,
        'education': 0.15,
        'goal': 0.20,
    }

    total = (
        category_scores.get('skills', 0) * weights['skills'] +
        category_scores.get('interest', 0) * weights['interest'] +
        category_scores.get('education', 0) * weights['education'] +
        category_scores.get('goal', 0) * weights['goal']
    )

    return normalize_score(total)


def match_careers(user_profile, careers=None):
    """Match a user profile against all career pathways.

    Calculates scores for each career and returns them sorted by suitability.

    Args:
        user_profile: dict with keys: skills, interests, education, goals
        careers: list of career dicts (uses default dataset if None)

    Returns:
        list of dicts with career info + scores, sorted by total_score descending
    """
    if careers is None:
        from backend.models.career_model import get_all_careers
        careers = get_all_careers()

    user_skills = user_profile.get('skills', [])
    user_interests = user_profile.get('interests', [])
    user_education = user_profile.get('education', {})
    user_goals = user_profile.get('career_goals', [])

    results = []

    for career in careers:
        # Calculate individual category scores
        skills_score = calculate_skills_match(user_skills, career['required_skills'])
        interest_score = calculate_interest_alignment(user_interests, career['relevant_interests'])
        education_score = calculate_education_relevance(
            user_education.get('education_level', '') if isinstance(user_education, dict) else user_education,
            career.get('education_requirements', '')
        )
        goal_score = calculate_goal_fit(user_goals, career.get('goals', ''))

        # Calculate total weighted score
        category_scores = {
            'skills': skills_score,
            'interest': interest_score,
            'education': education_score,
            'goal': goal_score,
        }
        total_score = calculate_total_score(category_scores)

        result = {
            'career': career,
            'category_scores': category_scores,
            'total_score': total_score,
        }
        results.append(result)

    # Sort by total score descending, then by number of matching skills as tiebreaker
    results.sort(key=lambda r: (
        r['total_score'],
        sum(1 for s in r['category_scores'].values() if s > 60),
    ), reverse=True)

    return results
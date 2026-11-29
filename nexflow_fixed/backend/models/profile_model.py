"""Profile model for student profile management."""
from datetime import datetime, timezone


def create_profile_doc(user_id, education_level=None, degree=None,
                       current_year=None, institution=None,
                       skills=None, interests=None, career_goals=None,
                       preferences=None):
    """Create a new profile document for MongoDB."""
    now = datetime.now(timezone.utc).isoformat()

    default_skills = skills or []
    default_interests = interests or []
    default_career_goals = career_goals or []
    default_preferences = preferences or {}

    return {
        'user_id': user_id,
        'education': {
            'education_level': education_level,
            'degree': degree,
            'current_academic_year': current_year,
            'institution': institution,
        },
        'skills': default_skills,
        'interests': default_interests,
        'career_goals': default_career_goals,
        'preferences': default_preferences,
        'updated_at': now,
    }


def update_profile_doc(user_id, **updates):
    """Update profile fields."""
    update = {}
    for key, value in updates.items():
        if value is not None:
            update[key] = value

    update['updated_at'] = datetime.now(timezone.utc).isoformat()

    return {
        '$set': update,
        '$currentDate': {'updated_at': True}
    }


def add_skill(user_id, skill):
    """Add a skill to the user's profile."""
    return {
        '$push': {'skills': skill},
        '$set': {'updated_at': datetime.now(timezone.utc).isoformat()}
    }


def add_interest(user_id, interest):
    """Add an interest to the user's profile."""
    return {
        '$push': {'interests': interest},
        '$set': {'updated_at': datetime.now(timezone.utc).isoformat()}
    }


def remove_skill(user_id, skill):
    """Remove a skill from the user's profile."""
    return {
        '$pull': {'skills': skill},
        '$set': {'updated_at': datetime.now(timezone.utc).isoformat()}
    }


def remove_interest(user_id, interest):
    """Remove an interest from the user's profile."""
    return {
        '$pull': {'interests': interest},
        '$set': {'updated_at': datetime.now(timezone.utc).isoformat()}
    }
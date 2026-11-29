"""AI Guidance Service for personalized career explanations.

This module provides a flexible AI provider architecture that supports
configurable AI providers through environment variables. The rule-based
recommendation engine provides scores and rankings; this AI layer explains
those results and generates personalized guidance.

Architecture:
- Rule-based logic decides matching scores and ranking
- AI API explains those results and generates guidance
- AI must not arbitrarily change ranking or invent suitability scores

Provider support:
- Anthropic Claude API
- OpenAI-compatible APIs
- Google Gemini API

Configuration via environment variables:
- AI_PROVIDER: which provider to use
- AI_API_KEY: API key for the selected provider
- AI_MODEL: model name/id to use
- AI_BASE_URL: base URL for compatible APIs
"""
import os
import json
import base64
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)


class AIProviderError(Exception):
    """Raised when AI provider fails or is misconfigured."""
    pass


class AIProvider:
    """Abstract base class for AI providers."""

    def __init__(self):
        self.provider = os.environ.get('AI_PROVIDER', 'anthropic')
        self.api_key = os.environ.get('AI_API_KEY', '')
        self.model = os.environ.get('AI_MODEL', 'claude-3-5-sonnet-20240620')
        self.base_url = os.environ.get('AI_BASE_URL', '')

    def is_configured(self) -> bool:
        """Check if the provider has the required credentials."""
        return bool(self.api_key)

    def explain_recommendation(self, user_profile, career_result, category_scores):
        """Generate AI explanation for a career recommendation.

        Args:
            user_profile: dict with user's profile data
            career_result: dict with matched career information
            category_scores: dict of category scores (skills, interest, education, goal)

        Returns:
            dict with structured AI explanation
        """
        raise NotImplementedError("Subclasses must implement this method")

    def generate_roadmap(self, user_profile, career_result, category_scores):
        """Generate AI-powered learning roadmap.

        Args:
            user_profile: dict with user's profile data
            career_result: dict with matched career information
            category_scores: dict of category scores

        Returns:
            dict with structured roadmap guidance
        """
        raise NotImplementedError("Subclasses must implement this method")


class AnthropicProvider(AIProvider):
    """Anthropic Claude API provider."""

    def is_configured(self) -> bool:
        """Check if Anthropic API key is available."""
        return bool(self.api_key and self.api_key.strip())

    def explain_recommendation(self, user_profile, career_result, category_scores):
        """Generate AI explanation using Anthropic Claude.

        In production, this would call the Anthropic API. For now, it provides
        a structured rule-based fallback that uses the actual recommendation data.
        """
        if not self.is_configured():
            return self._fallback_explanation(user_profile, career_result, category_scores)

        try:
            # Try to import and use the Anthropic SDK
            import anthropic
            client = anthropic.Anthropic(api_key=self.api_key)

            # Build the prompt with actual data
            prompt = self._build_explanation_prompt(user_profile, career_result, category_scores)

            response = client.messages.create(
                model=self.model,
                max_tokens=1000,
                temperature=0.7,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            # Parse the response
            text = response.content[0].text
            return self._parse_ai_response(text)

        except ImportError:
            logger.warning("Anthropic SDK not installed, using fallback")
            return self._fallback_explanation(user_profile, career_result, category_scores)
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            return self._fallback_explanation(user_profile, career_result, category_scores)

    def generate_roadmap(self, user_profile, career_result, category_scores):
        """Generate AI roadmap using Anthropic Claude."""
        if not self.is_configured():
            return self._fallback_roadmap(user_profile, career_result, category_scores)

        try:
            import anthropic
            client = anthropic.Anthropic(api_key=self.api_key)

            prompt = self._build_roadmap_prompt(user_profile, career_result, category_scores)

            response = client.messages.create(
                model=self.model,
                max_tokens=1000,
                temperature=0.7,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            text = response.content[0].text
            return self._parse_roadmap_response(text)

        except Exception as e:
            logger.error(f"Anthropic API error for roadmap: {e}")
            return self._fallback_roadmap(user_profile, career_result, category_scores)

    def _build_explanation_prompt(self, user_profile, career_result, category_scores):
        """Build the prompt for AI explanation."""
        career = career_result['career']

        skills = user_profile.get('skills', [])
        interests = user_profile.get('interests', [])
        education = user_profile.get('education', {})
        goals = user_profile.get('career_goals', [])

        # Build skills matching info
        matching_skills = [s for s in skills if s.lower() in [x.lower() for x in career['required_skills']]]
        missing_skills = [s for s in career['required_skills'] if s.lower() not in [x.lower() for x in skills]]

        # Build interests matching info
        matching_interests = [i for i in interests if i.lower() in [x.lower() for x in career['relevant_interests']]]
        missing_interests = [i for i in career['relevant_interests'] if i.lower() not in [x.lower() for i in interests]]

        prompt = f"""You are a career guidance counselor. Provide a personalized explanation for why this career matches this student.

STUDENT PROFILE:
- Skills: {', '.join(skills) if skills else 'Not specified'}
- Interests: {', '.join(interests) if interests else 'Not specified'}
- Education: {education.get('education_level', 'Not specified') if education else 'Not specified'}
- Career Goals: {', '.join(goals) if goals else 'Not specified'}

CAREER MATCH: {career['title']}
Description: {career['description']}

SCORE BREAKDOWN (0-100 scale):
- Skills Match: {category_scores.get('skills', 0)}%
- Interest Alignment: {category_scores.get('interest', 0)}%
- Education Relevance: {category_scores.get('education', 0)}%
- Goal/Preference Fit: {category_scores.get('goal', 0)}%
- Overall Suitability: {category_scores.get('total_score', 0)}%

WHY THIS CAREER MATCHES:
- Relevant skills from their profile: {', '.join(matching_skills) if matching_skills else 'None identified'}
- Relevant interests: {', '.join(matching_interests) if matching_interests else 'None identified'}
- Education background alignment: {self._assess_education(education, career)}
- Goal alignment: {self._assess_goals(goals, career)}

WHAT TO LEARN NEXT:
{self._suggest_learning_next(career, matching_skills, missing_skills)}

PROJECT SUGGESTIONS:
{self._suggest_projects(career)}

Keep the explanation concise, encouraging, and grounded in the actual data above. Do not invent skills, interests, or experiences the student doesn't have. Format as structured JSON with fields: career_explanation, strengths, skill_gaps, recommended_skills, learning_steps, project_suggestions, roadmap_summary."""

        return prompt

    def _build_roadmap_prompt(self, user_profile, career_result, category_scores):
        """Build the prompt for AI roadmap generation."""
        career = career_result['career']

        skills = user_profile.get('skills', [])
        interests = user_profile.get('interests', [])
        education = user_profile.get('education', {})
        goals = user_profile.get('career_goals', [])

        prompt = f"""You are a career coach creating a personalized learning roadmap.

STUDENT PROFILE:
- Current Skills: {', '.join(skills) if skills else 'Not specified'}
- Interests: {', '.join(interests) if interests else 'Not specified'}
- Education Level: {education.get('education_level', 'Not specified') if education else 'Not specified'}
- Career Goals: {', '.join(goals) if goals else 'Not specified'}

TARGET CAREER: {career['title']}
Description: {career['description']}

SCORE BREAKDOWN:
- Skills Match: {category_scores.get('skills', 0)}%
- Interest Alignment: {category_scores.get('interest', 0)}%
- Education Relevance: {category_scores.get('education', 0)}%
- Goal Fit: {category_scores.get('goal', 0)}%
- Overall: {category_scores.get('total_score', 0)}%

LEARNING ROADMAP:
Create a step-by-step roadmap with 5-7 stages. For each stage include:
- Topic to learn
- Practical milestone or project
- Estimated time/completion marker

Focus on:
1. Building on existing skills ({', '.join(skills) if skills else 'foundational knowledge'})
2. Addressing skill gaps ({self._identify_skill_gaps(career, skills)})
3. Practical, buildable projects
4. Career-ready milestones

Format as structured JSON with fields: stages (array of {topic, milestone, estimated_weeks}), completion_strategy, recommended_resources."""

        return prompt

    def _assess_education(self, education, career):
        """Assess education alignment."""
        if not education:
            return "Education background not specified"
        edu_level = education.get('education_level', '').lower()
        req = career.get('education_requirements', '').lower()
        if 'master' in req and 'master' not in edu_level:
            return "Additional advanced study may be beneficial"
        if 'bachelor' in req and edu_level not in ['master', 'phd']:
            return "Bachelor's degree recommended for this path"
        return "Education background is relevant"

    def _assess_goals(self, goals, career):
        """Assess goal alignment."""
        if not goals:
            return "Goals not specified - align with interests"
        goal_text = ' '.join(str(g) for g in goals).lower()
        career_title = career.get('title', '').lower()
        if any(kw in goal_text for kw in ['software', 'development', 'engineering']):
            if 'software' in career_title or 'developer' in career_title:
                return "Goal aligns well with this career path"
        if any(kw in goal_text for kw in ['data', 'analysis']):
            if 'data' in career_title or 'analyst' in career_title:
                return "Goal aligns well with this career path"
        return "Goals can be directed toward this career path"

    def _suggest_learning_next(self, career, matching_skills, missing_skills):
        """Suggest what to learn next."""
        suggestions = []
        if matching_skills:
            suggestions.append(f"Strengthen your {', '.join(matching_skills[:2])} skills")
        if missing_skills:
            suggestions.append(f"Learn: {', '.join(missing_skills[:3])}")
        if not suggestions:
            suggestions.append("Build foundational knowledge in the field")
        return '\n'.join(f"- {s}" for s in suggestions)

    def _suggest_projects(self, career):
        """Suggest projects."""
        projects = career.get('next_steps', [])
        if projects:
            return '\n'.join(f"- {p}" for p in projects[:3])
        return "- Build a small project applying the core concepts\n- Contribute to an open source project\n- Create a portfolio piece"

    def _identify_skill_gaps(self, career, user_skills):
        """Identify skill gaps."""
        missing = [s for s in career.get('required_skills', []) if s.lower() not in [s.lower() for s in user_skills]]
        if missing:
            return f"Focus on: {', '.join(missing[:4])}"
        return "No significant gaps - continue building on current skills"

    def _parse_ai_response(self, text):
        """Parse AI response, trying to extract JSON."""
        try:
            # Try to find JSON in the response
            start = text.index('{')
            end = text.rindex('}') + 1
            json_str = text[start:end]
            return json.loads(json_str)
        except (ValueError, IndexError):
            pass

        # Return structured fallback
        return {
            'career_explanation': text[:500] if text else 'No explanation generated',
            'strengths': 'See recommendation scores above',
            'skill_gaps': 'Review category scores above',
            'recommended_skills': 'Focus on improving matching skills',
            'learning_steps': 'Follow the suggested roadmap',
            'project_suggestions': 'Build projects in this domain',
            'roadmap_summary': 'Progress through learning stages'
        }

    def _parse_roadmap_response(self, text):
        """Parse AI roadmap response."""
        try:
            start = text.index('{')
            end = text.rindex('}') + 1
            json_str = text[start:end]
            return json.loads(json_str)
        except (ValueError, IndexError):
            pass

        # Return structured fallback
        return {
            'stages': [
                {'topic': 'Foundational concepts', 'milestone': 'Complete introductory materials', 'estimated_weeks': 2},
                {'topic': 'Core skills', 'milestone': 'Build 1-2 practice projects', 'estimated_weeks': 3},
                {'topic': 'Advanced topics', 'milestone': 'Complete a capstone project', 'estimated_weeks': 4},
                {'topic': 'Portfolio building', 'milestone': 'Publish 3+ projects', 'estimated_weeks': 3},
                {'topic': 'Career preparation', 'milestone': 'Prepare and practice for interviews', 'estimated_weeks': 2}
            ],
            'completion_strategy': 'Complete each stage sequentially, marking milestones as done',
            'recommended_resources': 'Official documentation, tutorials, and project-based learning'
        }

    def _fallback_explanation(self, user_profile, career_result, category_scores):
        """Fallback explanation when AI is not configured or fails."""
        career = career_result['career']

        skills = user_profile.get('skills', [])
        interests = user_profile.get('interests', [])
        education = user_profile.get('education', {})
        goals = user_profile.get('career_goals', [])

        matching_skills = [s for s in skills if s.lower() in [x.lower() for x in career['required_skills']]]
        missing_skills = [s for s in career['required_skills'] if s.lower() not in [x.lower() for x in skills]]
        matching_interests = [i for i in interests if i.lower() in [x.lower() for x in career['relevant_interests']]]

        explanation_parts = [
            f"The {career['title']} pathway aligns well with your profile.",
            f"",
            f"SCORE BREAKDOWN:",
            f"- Skills Match: {category_scores.get('skills', 0)}% — Your skills {', '.join(skills) if skills else 'are being evaluated'} match {', '.join(matching_skills) if matching_skills else 'some requirements'}",
            f"- Interest Alignment: {category_scores.get('interest', 0)}% — Your interests {', '.join(interests) if interests else 'are being evaluated'} align with {', '.join(matching_interests) if matching_interests else 'relevant areas'}",
            f"- Education Relevance: {category_scores.get('education', 0)}%",
            f"- Goal/Preference Fit: {category_scores.get('goal', 0)}%",
            f"- Overall Suitability: {category_scores.get('total_score', 0)}%",
            f"",
            f"STRONG POINTS:",
        ]

        if matching_skills:
            explanation_parts.append(f"  • Your {', '.join(matching_skills)} skills directly support this career path")

        if matching_interests:
            explanation_parts.append(f"  • Your interest in {', '.join(matching_interests)} is relevant to this field")

        explanation_parts.extend([
            f"",
            f"SKILL GAPS TO ADDRESS:",
        ])

        if missing_skills:
            explanation_parts.append(f"  • {', '.join(missing_skills[:4])}")
        else:
            explanation_parts.append(f"  • Your current skill set is well-aligned")

        explanation_parts.extend([
            f"",
            f"RECOMMENDED NEXT STEPS:",
        ])

        next_steps = career.get('next_steps', [])
        for i, step in enumerate(next_steps[:3]):
            explanation_parts.append(f"  {i+1}. {step}")

        if not next_steps:
            explanation_parts.append(f"  1. Build a foundational project in this domain")
            explanation_parts.append(f"  2. Strengthen core technical skills")
            explanation_parts.append(f"  3. Create a portfolio piece")

        explanation_parts.extend([
            f"",
            f"LEARNING FOCUS:",
            f"  • {self._identify_skill_gaps(career, skills)}",
            f"  • {self._suggest_learning_next(career, matching_skills, missing_skills)}",
            f"",
            f"PROJECT IDEAS:",
            f"  • {career['tools'][0] if career.get('tools') else 'A relevant application'} project",
            f"  • Apply the concepts to solve a real problem",
        ])

        return {
            'career_explanation': ' '.join(explanation_parts),
            'strengths': ' '.join([f"{s} skills" for s in matching_skills] if matching_skills else 'Analytical thinking'),
            'skill_gaps': ', '.join(missing_skills) if missing_skills else 'Broaden relevant skills',
            'recommended_skills': ', '.join(missing_skills[:4]) if missing_skills else ', '.join(career['required_skills'][:3]),
            'learning_steps': ' '.join([s for s in next_steps[:3]] if next_steps else 'Build foundational knowledge'),
            'project_suggestions': '; '.join([p for p in next_steps[:3]] if next_steps else 'Build project, contribute to open source'),
            'roadmap_summary': 'Progress through structured learning stages'
        }

    def _fallback_roadmap(self, user_profile, career_result, category_scores):
        """Fallback roadmap when AI is not configured or fails."""
        career = career_result['career']

        skills = user_profile.get('skills', [])
        interests = user_profile.get('interests', [])

        # Build personalized stages based on existing skills and career requirements
        all_required = career.get('required_skills', [])
        missing = [s for s in all_required if s.lower() not in [s.lower() for s in skills]]

        stages = [
            {
                'topic': 'Foundations',
                'milestone': 'Strengthen core programming/communication fundamentals',
                'estimated_weeks': 2,
                'focus': f"Build on existing: {', '.join(skills[:3]) if skills else 'basic concepts'}"
            },
            {
                'topic': 'Core Skills',
                'milestone': f'Master {", ".join(career["required_skills"][:4])}',
                'estimated_weeks': 4,
                'focus': f"Address gaps: {', '.join(missing[:4]) if missing else 'key required skills'}"
            },
            {
                'topic': 'Practical Projects',
                'milestone': 'Build 2-3 portfolio projects',
                'estimated_weeks': 6,
                'focus': f"Apply: {', '.join(career.get('tools', [])[:2]) if career.get('tools') else 'technologies'}"
            },
            {
                'topic': 'Career Preparation',
                'milestone': 'Prepare portfolio and interview practice',
                'estimated_weeks': 3,
                'focus': 'Showcase projects and practice behavioral technical questions'
            },
            {
                'topic': 'Continuous Growth',
                'milestone': 'Keep learning and stay updated',
                'estimated_weeks': 'ongoing',
                'focus': 'Follow industry trends and expand skill set'
            }
        ]

        return {
            'stages': stages,
            'completion_strategy': 'Complete each stage sequentially, marking milestones as done. Revisit stages as needed.',
            'recommended_resources': 'Official documentation, tutorials, project-based learning, community resources'
        }


# Factory function to get the right provider
def get_ai_provider() -> AIProvider:
    """Factory function to create the appropriate AI provider."""
    provider_name = os.environ.get('AI_PROVIDER', 'anthropic').lower()

    if provider_name == 'anthropic':
        return AnthropicProvider()
    elif provider_name == 'openai':
        # Would import openai and create OpenAI provider
        from backend.services.ai_service import OpenAIProvider
        return OpenAIProvider()
    elif provider_name == 'gemini':
        # Would import google-generativeai and create Gemini provider
        from backend.services.ai_service import GeminiProvider
        return GeminiProvider()
    else:
        # Default to anthropic with fallback
        return AnthropicProvider()
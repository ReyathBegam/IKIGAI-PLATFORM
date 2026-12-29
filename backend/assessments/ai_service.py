import os
from typing import List
from pydantic import BaseModel, Field
from .models import CareerPath


# =========================================
# 1. STRUCTURED OUTPUT SCHEMA (Pydantic)
# =========================================
class CareerRecommendation(BaseModel):
    title: str = Field(description="Career path title")
    match_score: int = Field(description="Alignment score from 60 to 98")
    reason: str = Field(
        description="2-3 sentences explaining why this fits, directly referencing the user's actual answers"
    )
    key_alignment: str = Field(
        description="Two primary Ikigai pillars aligned, e.g. 'Interests + Strengths'"
    )


class IkigaiAnalysis(BaseModel):
    summary: str = Field(
        description="2-3 sentence personalized synthesis of the user's Ikigai profile"
    )
    recommendations: List[CareerRecommendation] = Field(
        description="Exactly 3 ranked career recommendations"
    )
    current_skills: List[str] = Field(
        description="3-5 relevant strengths or skills the user already demonstrates"
    )
    gap_skills: List[str] = Field(
        description="3-5 specific skills to learn next for the top recommended career"
    )
    next_step: str = Field(
        description="One concrete, actionable 30-day step the user can take right away"
    )


# =========================================
# 2. RULE-BASED FALLBACK (USED IF AI IS UNAVAILABLE)
# =========================================
def build_fallback_analysis(attempt):
    chosen_tags = set(
        attempt.responses.exclude(selected_option__isnull=True)
        .values_list('selected_option__tag', flat=True)
    )

    recommendations = []
    for career in CareerPath.objects.filter(is_active=True):
        career_tags = {t.strip().lower() for t in career.tags.split(',') if t.strip()}
        overlap = len(chosen_tags & career_tags)
        match_score = min(96, 68 + overlap * 10 + (attempt.overall_score // 10))
        recommendations.append({
            'title': career.title,
            'match_score': match_score,
            'reason': career.summary,
            'key_alignment': career.get_primary_dimension_display().split(' (')[0],
            'required_skills': [s.strip() for s in career.required_skills.split(',') if s.strip()],
        })

    recommendations.sort(key=lambda x: x['match_score'], reverse=True)
    top_recommendations = recommendations[:3]

    profile = getattr(attempt.user, 'profile', None)
    user_skills_raw = profile.skills if profile and profile.skills else ''
    current_skills = [s.strip() for s in user_skills_raw.split(',') if s.strip()]
    current_skills_lower = {s.lower() for s in current_skills}

    gap_skills = []
    if top_recommendations:
        for skill in top_recommendations[0]['required_skills']:
            if skill.lower() not in current_skills_lower:
                gap_skills.append(skill)

    # Strip helper key before saving JSON
    clean_recs = [
        {k: v for k, v in rec.items() if k != 'required_skills'}
        for rec in top_recommendations
    ]

    return {
        'source': 'fallback',
        'summary': (
            f"Based on your assessment scores (overall alignment: {attempt.overall_score}%), "
            "here are the career paths that best match your selected interests, strengths, and values."
        ),
        'recommendations': clean_recs,
        'current_skills': current_skills,
        'gap_skills': gap_skills,
        'next_step': (
            f"Pick one skill from your gap list and complete a small hands-on mini-project within the next 30 days."
        ),
    }


# =========================================
# 3. BUILD GROUNDED PROMPT FROM REAL ANSWERS
# =========================================
def _build_prompt(attempt):
    profile = getattr(attempt.user, 'profile', None)
    profile_text = (
        f"Education/Role: {profile.education or 'Not specified'}\n"
        f"Listed Skills: {profile.skills or 'Not specified'}\n"
        f"Bio/Goal: {profile.bio or 'Not specified'}"
        if profile
        else "No profile details provided."
    )

    responses_lines = []
    for resp in attempt.responses.select_related('question', 'selected_option').all():
        dim = resp.question.get_dimension_display().split(' (')[0]
        choice = resp.selected_option.label if resp.selected_option else 'None'
        reflection = resp.descriptive_answer or 'None'
        responses_lines.append(
            f"- [{dim}] Q: {resp.question.text}\n"
            f"  Selected Option: {choice}\n"
            f"  Written Reflection: {reflection}"
        )

    catalog_lines = [
        f"- {c.title}: {c.summary} (Key skills: {c.required_skills})"
        for c in CareerPath.objects.filter(is_active=True)
    ]

    return (
        "Analyze this user's completed 5-dimensional Ikigai career assessment.\n\n"
        f"USER PROFILE:\n{profile_text}\n\n"
        "DIMENSION SCORES (0-100):\n"
        f"- Interests: {attempt.interests_score}%\n"
        f"- Strengths: {attempt.strengths_score}%\n"
        f"- Values: {attempt.values_score}%\n"
        f"- Opportunities: {attempt.opportunities_score}%\n"
        f"- Directions: {attempt.directions_score}%\n"
        f"- Overall: {attempt.overall_score}%\n\n"
        "USER'S ACTUAL RESPONSES:\n"
        + "\n".join(responses_lines)
        + "\n\nAVAILABLE CAREER CATALOG (prioritize best fits from this list, adapting reasons to the user):\n"
        + "\n".join(catalog_lines)
    )


# =========================================
# 4. CALL GEMINI INTERACTIONS API
# =========================================
def generate_ikigai_analysis(attempt):
    api_key = os.getenv('GEMINI_API_KEY', '').strip()
    if not api_key or api_key == 'your_real_gemini_api_key_here':
        return build_fallback_analysis(attempt)

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = _build_prompt(attempt)

        interaction = client.interactions.create(
            model='gemini-3.5-flash-lite',
            system_instruction=(
                "You are a grounded, practical career counselor. "
                "Base every recommendation strictly on the user's profile, scores, and written reflections. "
                "Quote or paraphrase specific details from their reflections instead of giving generic advice."
            ),
            input=prompt,
            response_format={
                'type': 'text',
                'mime_type': 'application/json',
                'schema': IkigaiAnalysis.model_json_schema(),
            },
            store=False,
        )

        if getattr(interaction, 'status', None) not in (None, 'completed'):
            raise ValueError(f"Incomplete interaction status: {interaction.status}")

        parsed = IkigaiAnalysis.model_validate_json(interaction.output_text)
        result = parsed.model_dump()
        result['source'] = 'gemini'
        return result

    except Exception as exc:
        print(f"[Ikigai AI Service] Gemini call failed, using fallback: {exc}")
        return build_fallback_analysis(attempt)
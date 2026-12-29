from django.db import models
from django.contrib.auth.models import User


class Dimension(models.TextChoices):
    INTERESTS = 'interests', 'Interests (What you love)'
    STRENGTHS = 'strengths', 'Strengths (What you are good at)'
    VALUES = 'values', 'Values (What matters to you)'
    OPPORTUNITIES = 'opportunities', 'Opportunities (What the world needs)'
    DIRECTIONS = 'directions', 'Suggested Directions (Career alignment)'


class Question(models.Model):
    QUESTION_TYPES = [
        ('mcq', 'Multiple Choice'),
        ('descriptive', 'Descriptive'),
    ]

    dimension = models.CharField(max_length=20, choices=Dimension.choices)
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, default='mcq')
    text = models.TextField()
    hint = models.CharField(max_length=255, blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    # Optional dynamic branching: show this question only if a previous option tag was chosen
    trigger_option_tag = models.CharField(
        max_length=50,
        blank=True,
        help_text="Leave blank for standard questions. Set a tag (e.g. 'analytical') for dynamic follow-ups.",
    )

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"[{self.get_dimension_display()}] {self.text[:60]}"


class QuestionOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    label = models.CharField(max_length=255)
    tag = models.CharField(max_length=50, help_text="e.g., analytical, creative, people, strategy")
    score_weight = models.PositiveIntegerField(default=4, help_text="Score weight from 1 to 5")

    def __str__(self):
        return f"{self.label} ({self.tag})"


class AssessmentAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assessment_attempts')
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    # 5-Dimension Scores (0–100)
    interests_score = models.PositiveIntegerField(default=0)
    strengths_score = models.PositiveIntegerField(default=0)
    values_score = models.PositiveIntegerField(default=0)
    opportunities_score = models.PositiveIntegerField(default=0)
    directions_score = models.PositiveIntegerField(default=0)
    overall_score = models.PositiveIntegerField(default=0)

    # Stores grounded AI analysis (recommendations, explanations, skills gap)
    ai_analysis = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} — {self.overall_score}% ({self.created_at.strftime('%Y-%m-%d')})"


class UserResponse(models.Model):
    attempt = models.ForeignKey(AssessmentAttempt, on_delete=models.CASCADE, related_name='responses')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(QuestionOption, on_delete=models.SET_NULL, null=True, blank=True)
    descriptive_answer = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('attempt', 'question')

    def __str__(self):
        return f"Response to Q{self.question.id} by {self.attempt.user.username}"


class CareerPath(models.Model):
    title = models.CharField(max_length=150, unique=True)
    summary = models.TextField()
    primary_dimension = models.CharField(max_length=20, choices=Dimension.choices)
    required_skills = models.TextField(help_text="Comma-separated key skills for this career")
    tags = models.CharField(max_length=255, blank=True, help_text="Comma-separated matching tags (e.g., analytical, software_ai)")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title
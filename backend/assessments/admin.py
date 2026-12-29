from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Question, QuestionOption, CareerPath, AssessmentAttempt, UserResponse


class QuestionOptionInline(admin.TabularInline):
    model = QuestionOption
    extra = 1
    fields = ('label', 'tag', 'score_weight')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        'short_text',
        'dimension',
        'question_type',
        'order',
        'trigger_option_tag',
        'is_active',
    )
    list_editable = ('order', 'is_active')
    list_filter = ('dimension', 'question_type', 'is_active')
    search_fields = ('text', 'hint', 'trigger_option_tag')
    ordering = ('order', 'id')
    inlines = [QuestionOptionInline]

    @admin.display(description='Question')
    def short_text(self, obj):
        return obj.text[:75] + ('...' if len(obj.text) > 75 else '')


@admin.register(CareerPath)
class CareerPathAdmin(admin.ModelAdmin):
    list_display = ('title', 'primary_dimension', 'tags', 'is_active')
    list_editable = ('is_active',)
    list_filter = ('primary_dimension', 'is_active')
    search_fields = ('title', 'summary', 'required_skills', 'tags')


class UserResponseInline(admin.TabularInline):
    model = UserResponse
    extra = 0
    can_delete = False
    readonly_fields = ('question', 'selected_option', 'descriptive_answer', 'created_at')
    fields = ('question', 'selected_option', 'descriptive_answer', 'created_at')

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(AssessmentAttempt)
class AssessmentAttemptAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'overall_score',
        'interests_score',
        'strengths_score',
        'values_score',
        'opportunities_score',
        'directions_score',
        'is_completed',
        'completed_at',
    )
    list_filter = ('is_completed', 'completed_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = (
        'user',
        'is_completed',
        'overall_score',
        'interests_score',
        'strengths_score',
        'values_score',
        'opportunities_score',
        'directions_score',
        'ai_analysis',
        'created_at',
        'completed_at',
    )
    inlines = [UserResponseInline]

    def has_add_permission(self, request):
        return False
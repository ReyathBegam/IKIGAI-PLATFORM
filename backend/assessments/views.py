import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Question, QuestionOption, AssessmentAttempt, UserResponse, Dimension
from .ai_service import generate_ikigai_analysis, build_fallback_analysis
from .pdf_service import build_ikigai_pdf


def home(request):
    return render(request, 'index.html')


def _get_analysis_snapshot(attempt):
    """Returns the stored AI snapshot, or computes a fallback for older attempts."""
    analysis = attempt.ai_analysis or {}
    if not analysis.get('recommendations'):
        analysis = build_fallback_analysis(attempt)
    return analysis


def _render_dashboard(request, attempt):
    analysis = _get_analysis_snapshot(attempt)
    chart_scores = [
        attempt.interests_score,
        attempt.strengths_score,
        attempt.values_score,
        attempt.opportunities_score,
        attempt.directions_score,
    ]
    return render(
        request,
        'assessments/dashboard.html',
        {
            'attempt': attempt,
            'chart_scores': chart_scores,
            'ai_source': analysis.get('source', 'fallback'),
            'ai_summary': analysis.get('summary', ''),
            'recommendations': analysis.get('recommendations', []),
            'current_skills': analysis.get('current_skills', []),
            'gap_skills': analysis.get('gap_skills', []),
            'next_step': analysis.get('next_step', ''),
        },
    )


@login_required(login_url='login')
def assessment_view(request):
    return render(request, 'assessments/assessment.html')


@login_required(login_url='login')
def api_questions(request):
    """Returns all active questions and their options as JSON."""
    questions = Question.objects.filter(is_active=True).prefetch_related('options')
    data = []
    for q in questions:
        data.append({
            'id': q.id,
            'dimension': q.dimension,
            'dimension_label': q.get_dimension_display().split(' (')[0],
            'type': q.question_type,
            'text': q.text,
            'hint': q.hint,
            'order': q.order,
            'trigger_option_tag': q.trigger_option_tag,
            'options': [
                {
                    'id': opt.id,
                    'label': opt.label,
                    'tag': opt.tag,
                    'score_weight': opt.score_weight,
                }
                for opt in q.options.all()
            ],
        })
    return JsonResponse({'questions': data})


@login_required(login_url='login')
@require_POST
def api_submit_assessment(request):
    """Saves user responses, calculates scores, runs Gemini AI analysis, and stores the snapshot."""
    try:
        payload = json.loads(request.body)
        answers = payload.get('answers', {})
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON payload.'}, status=400)

    if not answers:
        return JsonResponse({'error': 'No answers provided.'}, status=400)

    attempt = AssessmentAttempt.objects.create(
        user=request.user,
        is_completed=True,
        completed_at=timezone.now(),
    )

    dim_points = {d.value: 0 for d in Dimension}
    dim_max = {d.value: 0 for d in Dimension}

    for q_id_str, ans in answers.items():
        try:
            question = Question.objects.get(id=int(q_id_str))
        except (Question.DoesNotExist, ValueError):
            continue

        selected_option = None
        option_id = ans.get('option_id')
        if option_id:
            selected_option = QuestionOption.objects.filter(
                id=option_id, question=question
            ).first()

        descriptive_text = (ans.get('text') or '').strip()

        UserResponse.objects.create(
            attempt=attempt,
            question=question,
            selected_option=selected_option,
            descriptive_answer=descriptive_text,
        )

        if question.question_type == 'mcq' and selected_option:
            dim_points[question.dimension] += selected_option.score_weight
            dim_max[question.dimension] += 5
        elif question.question_type == 'descriptive' and descriptive_text:
            length_score = min(5, max(2, len(descriptive_text) // 25 + 2))
            dim_points[question.dimension] += length_score
            dim_max[question.dimension] += 5

    def calc_percent(dim_key):
        if dim_max[dim_key] == 0:
            return 75
        return round((dim_points[dim_key] / dim_max[dim_key]) * 100)

    attempt.interests_score = calc_percent('interests')
    attempt.strengths_score = calc_percent('strengths')
    attempt.values_score = calc_percent('values')
    attempt.opportunities_score = calc_percent('opportunities')
    attempt.directions_score = calc_percent('directions')
    attempt.overall_score = round(
        (
            attempt.interests_score
            + attempt.strengths_score
            + attempt.values_score
            + attempt.opportunities_score
            + attempt.directions_score
        )
        / 5
    )
    attempt.save()

    attempt.ai_analysis = generate_ikigai_analysis(attempt)
    attempt.save(update_fields=['ai_analysis'])

    return JsonResponse({
        'status': 'success',
        'attempt_id': attempt.id,
        'redirect_url': '/dashboard/',
    })


@login_required(login_url='login')
def dashboard_view(request):
    attempt = AssessmentAttempt.objects.filter(
        user=request.user, is_completed=True
    ).first()
    if not attempt:
        return redirect('assessment')
    return _render_dashboard(request, attempt)


@login_required(login_url='login')
def dashboard_detail_view(request, attempt_id):
    """Displays a specific past AssessmentAttempt owned by the logged-in user."""
    attempt = get_object_or_404(
        AssessmentAttempt,
        id=attempt_id,
        user=request.user,
        is_completed=True,
    )
    return _render_dashboard(request, attempt)


@login_required(login_url='login')
def history_view(request):
    """Lists all past attempts and computes side-by-side deltas between two selected attempts."""
    attempts = list(
        AssessmentAttempt.objects.filter(user=request.user, is_completed=True)
    )

    attempt_rows = []
    for item in attempts:
        recs = (item.ai_analysis or {}).get('recommendations', [])
        top_career = recs[0]['title'] if recs else 'View Report'
        attempt_rows.append({'attempt': item, 'top_career': top_career})

    attempt_a = None
    attempt_b = None
    comparison = []
    overall_delta = None

    if len(attempts) >= 2:
        by_id = {str(a.id): a for a in attempts}
        req_a = request.GET.get('attempt_a')
        req_b = request.GET.get('attempt_b')

        attempt_a = by_id.get(req_a, attempts[0])
        attempt_b = by_id.get(req_b, attempts[1])

        dimensions = [
            ('Interests', attempt_a.interests_score, attempt_b.interests_score),
            ('Strengths', attempt_a.strengths_score, attempt_b.strengths_score),
            ('Values', attempt_a.values_score, attempt_b.values_score),
            ('Opportunities', attempt_a.opportunities_score, attempt_b.opportunities_score),
            ('Directions', attempt_a.directions_score, attempt_b.directions_score),
        ]
        for label, score_a, score_b in dimensions:
            comparison.append({
                'label': label,
                'score_a': score_a,
                'score_b': score_b,
                'delta': score_a - score_b,
            })
        overall_delta = attempt_a.overall_score - attempt_b.overall_score

    return render(
        request,
        'assessments/history.html',
        {
            'attempts': attempts,
            'attempt_rows': attempt_rows,
            'attempt_a': attempt_a,
            'attempt_b': attempt_b,
            'comparison': comparison,
            'overall_delta': overall_delta,
        },
    )


@login_required(login_url='login')
def download_pdf_view(request, attempt_id):
    """Generates and downloads a PDF report for the user's AssessmentAttempt."""
    attempt = get_object_or_404(
        AssessmentAttempt,
        id=attempt_id,
        user=request.user,
        is_completed=True,
    )
    analysis = _get_analysis_snapshot(attempt)
    pdf_bytes = build_ikigai_pdf(attempt, analysis)

    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="ikigai-report-{attempt.id}.pdf"'
    return response
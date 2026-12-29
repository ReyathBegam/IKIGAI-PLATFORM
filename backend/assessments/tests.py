import json
from io import StringIO
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import UserProfile
from .models import AssessmentAttempt, CareerPath, Dimension, Question, UserResponse
from .pdf_service import build_ikigai_pdf


class AssessmentPlatformTests(TestCase):
    def setUp(self):
        call_command('seed_ikigai', stdout=StringIO())
        self.user = User.objects.create_user(
            username='alice@example.com',
            email='alice@example.com',
            password='StrongPassword123!',
        )
        UserProfile.objects.create(
            user=self.user,
            full_name='Alice Learner',
            education='B.E. CSE',
            skills='Python, SQL',
        )
        self.other_user = User.objects.create_user(
            username='bob@example.com',
            email='bob@example.com',
            password='StrongPassword123!',
        )
        self.client.force_login(self.user)

    def test_seed_ikigai_is_idempotent(self):
        call_command('seed_ikigai', stdout=StringIO())
        self.assertEqual(Question.objects.count(), 10)
        self.assertEqual(CareerPath.objects.count(), 6)

    def test_api_questions_requires_login(self):
        anon = Client()
        response = anon.get(reverse('api_questions'))
        self.assertEqual(response.status_code, 302)

    def test_api_questions_returns_seeded_bank(self):
        response = self.client.get(reverse('api_questions'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data['questions']), 10)
        self.assertTrue(len(data['questions'][0]['options']) >= 4)

    @patch.dict('os.environ', {'GEMINI_API_KEY': ''})
    def test_submit_assessment_computes_scores_server_side_and_ignores_tampering(self):
        q_strength = Question.objects.get(dimension=Dimension.STRENGTHS, question_type='mcq')
        opt_strength = q_strength.options.get(tag='people', score_weight=4)
        q_values = Question.objects.get(dimension=Dimension.VALUES, question_type='mcq')
        opt_values = q_values.options.get(tag='autonomy', score_weight=4)

        payload = {
            'answers': {
                str(q_strength.id): {'option_id': opt_strength.id, 'text': ''},
                str(q_values.id): {'option_id': opt_values.id, 'text': ''},
            },
            'overall_score': 100,  # Client-submitted fake score must be ignored
        }
        response = self.client.post(
            reverse('api_submit_assessment'),
            data=json.dumps(payload),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['redirect_url'], '/dashboard/')

        attempt = AssessmentAttempt.objects.get(user=self.user)
        self.assertEqual(attempt.strengths_score, 80)
        self.assertEqual(attempt.values_score, 80)
        self.assertEqual(attempt.interests_score, 75)
        self.assertEqual(attempt.overall_score, 77)
        self.assertEqual(UserResponse.objects.filter(attempt=attempt).count(), 2)
        self.assertEqual(attempt.ai_analysis.get('source'), 'fallback')
        self.assertEqual(len(attempt.ai_analysis.get('recommendations', [])), 3)

    def test_submit_assessment_rejects_empty_answers(self):
        response = self.client.post(
            reverse('api_submit_assessment'),
            data=json.dumps({'answers': {}}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)

    def test_submit_assessment_enforces_csrf(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        response = csrf_client.post(
            reverse('api_submit_assessment'),
            data=json.dumps({'answers': {}}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 403)

    def test_users_cannot_view_or_download_other_users_attempts(self):
        other_attempt = AssessmentAttempt.objects.create(
            user=self.other_user,
            is_completed=True,
            completed_at=timezone.now(),
            overall_score=82,
        )
        detail_res = self.client.get(reverse('dashboard_detail', args=[other_attempt.id]))
        pdf_res = self.client.get(reverse('download_pdf', args=[other_attempt.id]))
        self.assertEqual(detail_res.status_code, 404)
        self.assertEqual(pdf_res.status_code, 404)

    def test_history_comparison_calculates_deltas(self):
        older = AssessmentAttempt.objects.create(
            user=self.user,
            is_completed=True,
            completed_at=timezone.now(),
            interests_score=70,
            strengths_score=70,
            values_score=70,
            opportunities_score=70,
            directions_score=70,
            overall_score=70,
        )
        newer = AssessmentAttempt.objects.create(
            user=self.user,
            is_completed=True,
            completed_at=timezone.now(),
            interests_score=90,
            strengths_score=80,
            values_score=80,
            opportunities_score=75,
            directions_score=75,
            overall_score=80,
        )
        response = self.client.get(
            reverse('history'),
            {'attempt_a': newer.id, 'attempt_b': older.id},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['overall_delta'], 10)
        self.assertContains(response, f'+20% vs #{older.id}')

    def test_pdf_download_and_xml_escaping(self):
        attempt = AssessmentAttempt.objects.create(
            user=self.user,
            is_completed=True,
            completed_at=timezone.now(),
            interests_score=85,
            strengths_score=80,
            values_score=90,
            opportunities_score=75,
            directions_score=80,
            overall_score=82,
            ai_analysis={
                'source': 'fallback',
                'summary': 'Strong fit for R&D <web> & "AI" systems.',
                'recommendations': [
                    {
                        'title': 'Full-Stack & AI Engineer',
                        'match_score': 90,
                        'reason': 'Matches Python <backend> & SQL work.',
                        'key_alignment': 'Interests + Strengths',
                    }
                ],
                'current_skills': ['Python', 'SQL & APIs'],
                'gap_skills': ['Cloud <Deployment>'],
                'next_step': 'Deploy one app with PostgreSQL.',
            },
        )
        pdf_bytes = build_ikigai_pdf(attempt, attempt.ai_analysis)
        self.assertTrue(pdf_bytes.startswith(b'%PDF'))

        response = self.client.get(reverse('download_pdf', args=[attempt.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(response.content.startswith(b'%PDF'))

    def test_non_staff_user_cannot_access_admin(self):
        response = self.client.get('/admin/')
        self.assertRedirects(response, '/admin/login/?next=/admin/')
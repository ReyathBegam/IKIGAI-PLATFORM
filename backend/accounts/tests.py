from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import UserProfile


class AuthenticationFlowTests(TestCase):
    def test_register_creates_user_hashed_password_and_profile(self):
        response = self.client.post(
            reverse('register'),
            {
                'full_name': 'Aarav Sharma',
                'email': 'Aarav@Example.com',
                'education': 'B.E. CSE',
                'password': 'StrongPassword123!',
                'confirm_password': 'StrongPassword123!',
            },
        )
        self.assertRedirects(response, reverse('profile'))

        user = User.objects.get(username='aarav@example.com')
        self.assertTrue(user.check_password('StrongPassword123!'))
        self.assertNotEqual(user.password, 'StrongPassword123!')

        profile = UserProfile.objects.get(user=user)
        self.assertEqual(profile.full_name, 'Aarav Sharma')
        self.assertEqual(profile.education, 'B.E. CSE')

    def test_register_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse('register'),
            {
                'full_name': 'Test User',
                'email': 'mismatch@example.com',
                'password': 'StrongPassword123!',
                'confirm_password': 'DifferentPassword123!',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Passwords do not match.')
        self.assertFalse(User.objects.filter(username='mismatch@example.com').exists())

    def test_register_rejects_duplicate_email_case_insensitive(self):
        User.objects.create_user(
            username='dup@example.com',
            email='dup@example.com',
            password='StrongPassword123!',
        )
        response = self.client.post(
            reverse('register'),
            {
                'full_name': 'Duplicate User',
                'email': 'DUP@example.com',
                'password': 'StrongPassword123!',
                'confirm_password': 'StrongPassword123!',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'An account with this email already exists.')
        self.assertEqual(User.objects.filter(username='dup@example.com').count(), 1)

    def test_profile_requires_authentication(self):
        response = self.client.get(reverse('profile'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('profile')}")

    def test_login_update_profile_and_logout_flow(self):
        User.objects.create_user(
            username='student@example.com',
            email='student@example.com',
            password='StrongPassword123!',
        )
        login_res = self.client.post(
            reverse('login'),
            {'email': 'student@example.com', 'password': 'StrongPassword123!'},
        )
        self.assertRedirects(login_res, reverse('profile'))

        update_res = self.client.post(
            reverse('profile'),
            {
                'full_name': 'Student One',
                'education': 'B.E. CSE',
                'skills': 'Python, Django, SQL',
                'bio': 'Building full-stack web applications.',
            },
        )
        self.assertEqual(update_res.status_code, 200)
        self.assertContains(update_res, 'Profile updated successfully!')

        profile = UserProfile.objects.get(user__username='student@example.com')
        self.assertEqual(profile.skills, 'Python, Django, SQL')

        logout_res = self.client.get(reverse('logout'))
        self.assertRedirects(logout_res, reverse('home'))

        after_logout = self.client.get(reverse('profile'))
        self.assertRedirects(after_logout, f"{reverse('login')}?next={reverse('profile')}")
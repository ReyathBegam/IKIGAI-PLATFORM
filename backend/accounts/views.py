from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import UserProfile


def register_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    error = ''
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        education = request.POST.get('education', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not full_name or not email or not password:
            error = 'Please fill in all required fields.'
        elif len(password) < 8:
            error = 'Password must be at least 8 characters long.'
        elif password != confirm_password:
            error = 'Passwords do not match.'
        elif User.objects.filter(username=email).exists():
            error = 'An account with this email already exists.'
        else:
            # Create the Django User (we use email as the unique username)
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
            )
            # Create the linked UserProfile
            UserProfile.objects.create(
                user=user,
                full_name=full_name,
                education=education,
            )
            login(request, user)
            return redirect('profile')

    return render(request, 'accounts/register.html', {'error': error})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    error = ''
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('profile')
        else:
            error = 'Invalid email or password. Please try again.'

    return render(request, 'accounts/login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required(login_url='login')
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    status_message = ''

    if request.method == 'POST':
        profile.full_name = request.POST.get('full_name', '').strip()
        profile.education = request.POST.get('education', '').strip()
        profile.skills = request.POST.get('skills', '').strip()
        profile.bio = request.POST.get('bio', '').strip()
        profile.save()
        status_message = 'Profile updated successfully!'

    return render(
        request,
        'accounts/profile.html',
        {'profile': profile, 'status_message': status_message},
    )
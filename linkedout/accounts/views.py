from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages


def signup_choice(request):
    return render(request, 'accounts/signup_choice.html')


def job_seeker_signup(request):
    from .forms import JobSeekerSignUpForm  # local import to avoid circulars if any
    if request.method == 'POST':
        form = JobSeekerSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Account created for {user.username}!')
            login(request, user)
            return redirect('seeker_dashboard')
    else:
        form = JobSeekerSignUpForm()
    return render(request, 'accounts/job_seeker_signup.html', {'form': form})


def recruiter_signup(request):
    from .forms import RecruiterSignUpForm
    if request.method == 'POST':
        form = RecruiterSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Account created for {user.username}!')
            login(request, user)
            return redirect('recruiter_dashboard')
    else:
        form = RecruiterSignUpForm()
    return render(request, 'accounts/recruiter_signup.html', {'form': form})


def user_login(request):
    """
    Login and route users based on role.
    - Honors ?next=... if provided.
    - Otherwise recruiter -> recruiter_dashboard, seeker -> seeker_dashboard, fallback -> home.index
    """
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)

                next_url = request.POST.get('next') or request.GET.get('next')
                if next_url:
                    return redirect(next_url)

                if hasattr(user, "is_recruiter") and user.is_recruiter():
                    return redirect('recruiter_dashboard')
                if hasattr(user, "is_job_seeker") and user.is_job_seeker():
                    return redirect('seeker_dashboard')

                return redirect('home.index')
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def dashboard_redirect(request):
    """
    Central router for /dashboard/ links. Do NOT name recruiter/seeker dashboards 'dashboard'.
    Templates should link to this name: 'dashboard_redirect'.
    """
    user = request.user
    if hasattr(user, "is_recruiter") and user.is_recruiter():
        return redirect('recruiter_dashboard')
    if hasattr(user, "is_job_seeker") and user.is_job_seeker():
        return redirect('seeker_dashboard')
    return redirect('home.index')


def user_logout(request):
    logout(request)
    return redirect('home.index')

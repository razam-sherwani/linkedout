from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import JobSeekerSignUpForm, RecruiterSignUpForm

def signup_choice(request):
    return render(request, 'accounts/signup_choice.html')

def job_seeker_signup(request):
    if request.method == 'POST':
        form = JobSeekerSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}!')
            login(request, user)
            return redirect('seeker_dashboard')
    else:
        form = JobSeekerSignUpForm()
    return render(request, 'accounts/job_seeker_signup.html', {'form': form})

def recruiter_signup(request):
    if request.method == 'POST':
        form = RecruiterSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}!')
            login(request, user)
            return redirect('recruiter_dashboard')
    else:
        form = RecruiterSignUpForm()
    return render(request, 'accounts/recruiter_signup.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                if user.is_recruiter():
                    return redirect('recruiter_dashboard')
                elif user.is_job_seeker():
                    return redirect('seeker_dashboard')
                else:
                    return redirect('home.index')
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

@login_required
def dashboard_redirect(request):
    if request.user.is_recruiter():
        return redirect('recruiter_dashboard')
    elif request.user.is_job_seeker():
        return redirect('seeker_dashboard')
    else:
        return redirect('home.index')

def user_logout(request):
    logout(request)
    return redirect('home.index')

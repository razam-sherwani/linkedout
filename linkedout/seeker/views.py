from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
    if not request.user.is_job_seeker():
        return redirect('recruiter_dashboard')
    return render(request, 'seeker/dashboard.html')

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

def index(request):
    return render(request, 'home/index.html')

@login_required
def dashboard_redirect(request):
    u = request.user
    is_seeker = getattr(u, "is_job_seeker", False)
    if callable(is_seeker):
        is_seeker = is_seeker()

    is_recruiter = getattr(u, "is_recruiter", False)
    if callable(is_recruiter):
        is_recruiter = is_recruiter()

    if is_seeker:
        return redirect("seeker_dashboard")     
    if is_recruiter:
        return redirect("recruiter_dashboard")  

    return redirect("home.index")
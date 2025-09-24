import json

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Job, Application
from .forms import JobForm
from django.http import JsonResponse

from common.utils import recruiter_required



@login_required
def dashboard(request):
    if not request.user.is_recruiter():
        return redirect('seeker_dashboard')
    return render(request, 'recruiter/dashboard.html')

@login_required
@recruiter_required
def job_create(request):
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            return redirect('my_jobs')
    else:
        form = JobForm()
    return render(request, 'recruiter/job_form.html', {'form': form})

@login_required
@recruiter_required
def job_edit(request, pk):
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect('my_jobs')
    else:
        form = JobForm(instance=job)
    return render(request, 'recruiter/job_form.html', {'form': form})


@login_required
@recruiter_required
def my_jobs(request):
    jobs = Job.objects.filter(recruiter=request.user)
    return render(request, 'recruiter/my_jobs.html', {'jobs': jobs})


@login_required
@recruiter_required
def job_kanban(request, job_id):
    """
    Render Kanban board for a single job.
    """
    job = get_object_or_404(Job, id=job_id, recruiter=request.user)

    applications_by_status = {
        "applied": job.applications.filter(status="applied"),
        "accepted": job.applications.filter(status="accepted"),
        "rejected": job.applications.filter(status="rejected"),
    }

    return render(
        request,
        "recruiter/kanban.html",
        {"job": job, "applications_by_status": applications_by_status}
    )


@login_required
@recruiter_required
def update_application_status(request, job_id, app_id):
    """
    Update the status of an application via AJAX POST.
    """
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    job = get_object_or_404(Job, id=job_id, recruiter=request.user)
    application = get_object_or_404(Application, id=app_id, job=job)

    try:
        data = json.loads(request.body)
        new_status = data.get("status")
        if new_status not in dict(Application.STATUS_CHOICES):
            return JsonResponse({"error": "Invalid status"}, status=400)
        application.status = new_status
        application.save()
        return JsonResponse({"success": True, "status": new_status})
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
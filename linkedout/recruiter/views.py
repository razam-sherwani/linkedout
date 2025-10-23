import json

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Job, Application
from django.http import JsonResponse, Http404
from common.utils import recruiter_required
from .forms import JobForm, CandidateSearchForm, JobLocationForm
from seeker.models import JobSeekerProfile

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
    job = get_object_or_404(Job, id=job_id, recruiter=request.user)

    statuses = ["applied", "accepted", "rejected"]

    applications_by_status = {
        status: job.applications.filter(status=status) for status in statuses
    }

    return render(
        request,
        "recruiter/kanban.html",
        {
            "job": job,
            "applications_by_status": applications_by_status,
            "statuses": statuses,
        }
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

@login_required
@recruiter_required
def candidate_search(request):
    form = CandidateSearchForm(request.GET or None)
    results = None
    if form.is_valid():
        headlines = form.cleaned_data.get('headlines', '').strip()
        skills = form.cleaned_data.get('skills', '').strip()
        education_institutions = form.cleaned_data.get('education_institutions', '').strip()
        education_degrees = form.cleaned_data.get('education_degrees', '').strip()
        education_fields_of_study = form.cleaned_data.get('education_fields_of_study', '').strip()
        work_companies = form.cleaned_data.get('work_companies', '').strip()
        work_positions = form.cleaned_data.get('work_positions', '').strip()
        link_titles = form.cleaned_data.get('link_titles', '').strip()
        link_urls = form.cleaned_data.get('link_urls', '').strip()
        locations = form.cleaned_data.get('locations', '').strip()
        projects = form.cleaned_data.get('projects', '').strip()

        queryset = JobSeekerProfile.objects.all()
        if headlines:
            queryset = queryset.filter(headline__icontains=headlines)
        if skills:
            queryset = queryset.filter(skills__icontains=skills)
        if education_institutions:
            queryset = queryset.filter(education__institution__icontains=education_institutions)
        if education_degrees:
            queryset = queryset.filter(education__degree__icontains=education_degrees)
        if education_fields_of_study:
            queryset = queryset.filter(education__field_of_study__icontains=education_fields_of_study)
        if work_companies:
            queryset = queryset.filter(work_experience__company__icontains=work_companies)
        if work_positions:
            queryset = queryset.filter(work_experience__position__icontains=work_positions)
        if link_titles:
            queryset = queryset.filter(links__title__icontains=link_titles)
        if link_urls:
            queryset = queryset.filter(links__url__icontains=link_urls)
        if locations:
            queryset = queryset.filter(headline__icontains=locations)
        if projects:
            queryset = queryset.filter(headline__icontains=projects)
        results = queryset.distinct()
    return render(request, 'recruiter/candidate_search.html', {'form': form, 'results': results})

@login_required
@recruiter_required
def job_location_edit(request, pk: int):
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    if request.method == "POST":
        form = JobLocationForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect('my_jobs')
    else:
        form = JobLocationForm(instance=job)
    return render(request, "recruiter/job_location_edit.html", {"form": form, "job": job})

def job_coords_json(request, pk: int):
    job = get_object_or_404(Job, pk=pk)
    return JsonResponse({
        "latitude": float(job.location_lat) if job.location_lat is not None else None,
        "longitude": float(job.location_lng) if job.location_lng is not None else None,
        "address": job.location_address or "",
        "title": job.title,
        "remote": job.remote,
    })
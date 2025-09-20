from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .models import Job
from .forms import JobForm

def recruiter_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated or not getattr(request.user, 'is_recruiter', False):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return _wrapped_view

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

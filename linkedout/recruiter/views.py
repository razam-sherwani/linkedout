from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Job
from .forms import JobForm, CandidateSearchForm
from common.utils import recruiter_required  # <-- import from common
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

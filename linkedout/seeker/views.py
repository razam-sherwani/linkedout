from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from recruiter.models import Job
from django.db import transaction
from .models import JobSeekerProfile
from .forms import JobSeekerProfileForm, EducationFormSet, WorkExperienceFormSet, ProfileLinkFormSet, JobSearchForm


@login_required
def dashboard(request):
    if not request.user.is_job_seeker():
        return redirect('recruiter_dashboard')

    # Check if user has a profile, if not redirect to create one
    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.info(request, "Please complete your profile to get started.")
        return redirect('seeker_profile_create')

    return render(request, 'seeker/dashboard.html', {'profile': profile})

@login_required
def profile_create(request):
    if not request.user.is_job_seeker():
        return redirect('recruiter_dashboard')

    if hasattr(request.user, 'jobseekerprofile'):
        return redirect('seeker_profile_edit')

    if request.method == 'POST':
        form = JobSeekerProfileForm(request.POST)
        education_formset = EducationFormSet(request.POST)
        experience_formset = WorkExperienceFormSet(request.POST)
        links_formset = ProfileLinkFormSet(request.POST)

        if form.is_valid() and education_formset.is_valid() and experience_formset.is_valid() and links_formset.is_valid():
            with transaction.atomic():
                profile = form.save(commit=False)
                profile.user = request.user
                profile.save()

                education_formset.instance = profile
                education_formset.save()

                experience_formset.instance = profile
                experience_formset.save()

                links_formset.instance = profile
                links_formset.save()

                messages.success(request, 'Profile created successfully!')
                return redirect('seeker_dashboard')
    else:
        form = JobSeekerProfileForm()
        education_formset = EducationFormSet()
        experience_formset = WorkExperienceFormSet()
        links_formset = ProfileLinkFormSet()

    return render(request, 'seeker/profile_form.html', {
        'form': form,
        'education_formset': education_formset,
        'experience_formset': experience_formset,
        'links_formset': links_formset,
        'title': 'Create Your Profile'
    })

@login_required
def profile_edit(request):
    if not request.user.is_job_seeker():
        return redirect('recruiter_dashboard')

    profile = get_object_or_404(JobSeekerProfile, user=request.user)

    if request.method == 'POST':
        form = JobSeekerProfileForm(request.POST, instance=profile)
        education_formset = EducationFormSet(request.POST, instance=profile)
        experience_formset = WorkExperienceFormSet(request.POST, instance=profile)
        links_formset = ProfileLinkFormSet(request.POST, instance=profile)

        if form.is_valid() and education_formset.is_valid() and experience_formset.is_valid() and links_formset.is_valid():
            with transaction.atomic():
                form.save()
                education_formset.save()
                experience_formset.save()
                links_formset.save()

                messages.success(request, 'Profile updated successfully!')
                return redirect('seeker_profile_view')
    else:
        form = JobSeekerProfileForm(instance=profile)
        education_formset = EducationFormSet(instance=profile)
        experience_formset = WorkExperienceFormSet(instance=profile)
        links_formset = ProfileLinkFormSet(instance=profile)

    return render(request, 'seeker/profile_form.html', {
        'form': form,
        'education_formset': education_formset,
        'experience_formset': experience_formset,
        'links_formset': links_formset,
        'title': 'Edit Your Profile'
    })

@login_required
def profile_view(request):
    if not request.user.is_job_seeker():
        return redirect('recruiter_dashboard')

    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.info(request, "Please complete your profile to view it.")
        return redirect('seeker_profile_create')

    return render(request, 'seeker/profile_view.html', {'profile': profile})

@login_required
def job_search(request): 
    if not request.user.is_job_seeker():
        return redirect('recruiter_dashboard')
    
    try: 
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.info(request, "You need to complete your profile before job search.")
        return redirect('seeker_profile_create')
    
    jobs = Job.objects.filter().order_by('-created_at')

    form = JobSearchForm(request.GET or None)

    if form.is_valid():
        title = form.cleaned_data.get('title')
        skills = form.cleaned_data.get('skills')
        location = form.cleaned_data.get('location')
        salary_min = form.cleaned_data.get('salary_min')
        salary_max = form.cleaned_data.get('salary_max')
        remote_type = form.cleaned_data.get('remote_type')
        visa_sponsorship = form.cleaned_data.get('visa_sponsorship')

        if title: 
            jobs = jobs.filter(
                Q(title__icontains=title) |
                Q(description__icontains=title)
            )
        
        if skills:
            jobs = jobs.filter(skills_required__icontains=skills)

        if location:
            jobs = jobs.filter(location__icontains=location)
        
        if salary_min:
            jobs = jobs.filter(
                Q(salary_max__gte=salary_min) | Q(salary_max__isnull=True)
            )
        
        if salary_max:
            jobs = jobs.filter(
                Q(salary_min__lte=salary_max) | Q(salary_min__isnull=True)
            )
        
        if remote_type:
            jobs = jobs.filter(remote_type=remote_type)
        
        if visa_sponsorship:
            jobs = jobs.filter(visa_sponsorship=True)

    context = {
        'form': form,
        'jobs': jobs,
    }
    return render(request, 'seeker/job_search.html', context)

@login_required
def job_detail(request, job_id):
    if not request.user.is_job_seeker():
        return redirect('recruiter_dashboard')
    
    job = get_object_or_404(Job, id=job_id)
    
    has_applied = job.applications.filter(job_seeker=request.user).exists()
    
    context = {
        'job': job,
        'has_applied': has_applied,
    }
    
    return render(request, 'seeker/job_detail.html', context)

@login_required
def apply_to_job(request, job_id):
    if not request.user.is_job_seeker():
        return redirect('recruiter_dashboard')
    
    job = get_object_or_404(Job, id=job_id)
    
    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.error(request, "Please complete your profile before applying to jobs.")
        return redirect('seeker_profile_create')
    
    if job.applications.filter(job_seeker=request.user).exists():
        messages.warning(request, "You have already applied to this job.")
        return redirect('seeker_job_detail', job_id=job_id)
    
    from recruiter.models import Application
    Application.objects.create(
        job_posting=job,
        job_seeker=request.user,
        cover_letter=request.POST.get('cover_letter', ''),
    )
    
    messages.success(request, f"Successfully applied to {job.title}!")
    return redirect('seeker_job_detail', job_id=job_id)
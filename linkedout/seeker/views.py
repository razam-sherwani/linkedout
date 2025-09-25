from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import JobSeekerProfile
from .forms import JobSeekerProfileForm, EducationFormSet, WorkExperienceFormSet, ProfileLinkFormSet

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

    # Check if profile already exists
    if hasattr(request.user, 'jobseekerprofile'):
        return redirect('seeker_profile_edit')

    if request.method == 'POST':
        form = JobSeekerProfileForm(request.POST)
        education_formset = EducationFormSet(request.POST)
        experience_formset = WorkExperienceFormSet(request.POST)
        links_formset = ProfileLinkFormSet(request.POST)

        if form.is_valid() and education_formset.is_valid() and experience_formset.is_valid() and links_formset.is_valid():
            # Check if at least one education entry is provided (only requirement)
            has_education = any(
                form_data.cleaned_data and not form_data.cleaned_data.get('DELETE', False)
                for form_data in education_formset.forms
                if form_data.cleaned_data
            )

            if not has_education:
                messages.error(request, 'Please add at least one education entry to complete your profile.')
            else:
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

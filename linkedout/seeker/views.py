from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from common.utils import seeker_required
from django.contrib import messages
from django.db.models import Q
from recruiter.models import Job, Application
from django.db import transaction
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.views.decorators.http import require_POST
import json
from decimal import Decimal

from .models import JobSeekerProfile
from .forms import JobSeekerProfileForm, EducationFormSet, WorkExperienceFormSet, ProfileLinkFormSet, JobSearchForm, PrivacySettingsForm
from geopy.distance import geodesic

User = get_user_model()


@login_required
def dashboard(request):
    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.info(request, "Please complete your profile to get started.")
        return redirect('seeker_profile_create')

    return render(request, 'seeker/dashboard.html', {'profile': profile})

@login_required
@seeker_required
def profile_create(request):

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
@seeker_required
def profile_edit(request):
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
@seeker_required
def profile_view(request):
    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.info(request, "Please complete your profile to view it.")
        return redirect('seeker_profile_create')

    raw_text = profile.messages_text.strip()
    recruiter_messages = [m.strip() for m in raw_text.split('---') if m.strip()]
    message_count = len(recruiter_messages)

    return render(request, 'seeker/profile_view.html', {
        'profile': profile,
        'recruiter_messages': recruiter_messages,
        'message_count': message_count,
    })

@login_required
@seeker_required
def job_search(request): 
    try: 
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.info(request, "You need to complete your profile before job search.")
        return redirect('seeker_profile_create')
    
    user_applied_job_ids = Application.objects.filter(jobseeker=request.user).values_list('job_id', flat=True)
    jobs = Job.objects.exclude(id__in=user_applied_job_ids).order_by('-created_at')

    form = JobSearchForm(request.GET or None)

    if form.is_valid():
        title = form.cleaned_data.get('title')
        skills = form.cleaned_data.get('skills')
        location = form.cleaned_data.get('location')
        salary_min = form.cleaned_data.get('salary_min')
        remote_type = form.cleaned_data.get('remote_type')
        visa_sponsorship = form.cleaned_data.get('visa_sponsorship')

        if title: 
            jobs = jobs.filter(
                Q(title__icontains=title) |
                Q(description__icontains=title)
            )
        
        if skills:
            jobs = jobs.filter(description__icontains=skills)

        if location:
            jobs = jobs.filter(location_address__icontains=location)
        
        if salary_min:
            jobs = jobs.filter(
                Q(salary_max__gte=salary_min) | Q(salary_max__isnull=True)
            )
        
        if remote_type:
            jobs = jobs.filter(remote=True)
        
        if visa_sponsorship:
            jobs = jobs.filter(visa_sponsorship=True)

    # Filter by user's preferred commute radius if profile and job locations exist
    try:
        profile = request.user.jobseekerprofile
        if profile.location_lat is not None and profile.location_lng is not None and profile.commute_radius:
            user_loc = (float(profile.location_lat), float(profile.location_lng))
            radius_miles = float(profile.commute_radius)

            # Only keep jobs that have numeric lat/lng and are within radius
            filtered_jobs = []
            for job in jobs:
                try:
                    job_lat = float(job.location_lat)
                    job_lng = float(job.location_lng)
                except Exception:
                    # skip jobs without proper location
                    continue

                job_loc = (job_lat, job_lng)
                distance = geodesic(user_loc, job_loc).miles
                if distance <= radius_miles:
                    filtered_jobs.append(job)

            # preserve ordering by created_at (queryset was ordered)
            jobs = filtered_jobs
    except JobSeekerProfile.DoesNotExist:
        pass

    context = {
        'form': form,
        'jobs': jobs,
    }
    return render(request, 'seeker/job_search.html', context)

@login_required
@seeker_required
def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    application = job.applications.filter(jobseeker=request.user).first()
    has_applied = application is not None
    
    context = {
        'job': job,
        'has_applied': has_applied,
        'application': application,
    }
    
    return render(request, 'seeker/job_detail.html', context)

@login_required
@seeker_required
def apply_to_job(request, job_id):
    if request.method != 'POST':
        return redirect('seeker_job_detail', job_id=job_id)
    
    job = get_object_or_404(Job, id=job_id)
    
    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.error(request, "Please complete your profile before applying to jobs.")
        return redirect('seeker_profile_create')
    
    if job.applications.filter(jobseeker=request.user).exists():
        messages.warning(request, "You have already applied to this job.")
        from_page = request.GET.get('from', '')
        if from_page == 'recommendations':
            return redirect(f"{reverse('seeker_job_detail', args=[job_id])}?from=recommendations")
        return redirect('seeker_job_detail', job_id=job_id)
    

    cover_letter = request.POST.get('cover_letter', '').strip()
    
    Application.objects.create(
        job=job,
        jobseeker=request.user,
        cover_letter=cover_letter,
    )
    
    if cover_letter:
        messages.success(request, f"Successfully applied to {job.title} with your personalized note!")
    else:
        messages.success(request, f"Successfully applied to {job.title}!")

    from_page = request.GET.get('from', '')
    if from_page == 'recommendations':
        return redirect(f"{reverse('seeker_job_detail', args=[job_id])}?from=recommendations")
    return redirect('seeker_job_detail', job_id=job_id)


@login_required
@seeker_required
def seeker_applications(request):
    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.info(request, "Please complete your profile to view applications.")
        return redirect('seeker_profile_create')
    
    applications = Application.objects.filter(jobseeker=request.user).select_related('job', 'job__recruiter').order_by('-created_at')
    
    context = {
        'applications': applications,
        'profile': profile,
    }
    return render(request, 'seeker/seeker_applications.html', context)
  
@login_required
@seeker_required
def jobs_map(request):
    profile, _ = JobSeekerProfile.objects.get_or_create(user=request.user)
    center_lat = float(profile.location_lat) if profile.location_lat is not None else 33.7756
    center_lng = float(profile.location_lng) if profile.location_lng is not None else -84.3963

    return render(request, 'seeker/jobs_map.html', {
        'has_location': (profile.location_lat is not None and profile.location_lng is not None),
        'center_lat': center_lat,
        'center_lng': center_lng,
        'commute_radius': float(profile.commute_radius) if profile.commute_radius is not None else 25.0,
    })


@login_required
def profile_json(request):
    """Return current user's jobseeker profile as JSON (useful for client-side apps).

    Returns minimal set of fields including commute_radius and location for map usage.
    """
    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        return JsonResponse({'error': 'no_profile'}, status=404)

    data = {
        'username': request.user.username,
        'commute_radius': float(profile.commute_radius) if profile.commute_radius is not None else None,
        'location_lat': float(profile.location_lat) if profile.location_lat is not None else None,
        'location_lng': float(profile.location_lng) if profile.location_lng is not None else None,
        'location_address': profile.location_address or '',
        'headline': profile.headline or '',
        'skills': profile.skills or '',
    }
    return JsonResponse(data)

@login_required
def jobs_json(request):

    jobs = list(Job.objects.values())

    return JsonResponse(jobs, safe=False)


@login_required
def privacy_settings(request):
    """View for job seekers to manage their profile privacy settings"""
    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.info(request, "Please complete your profile first.")
        return redirect('seeker_profile_create')
    
    if request.method == 'POST':
        # Normalize checkbox-like values: tests may send literal 'False' which is truthy
        data = request.POST.copy()
        checkbox_fields = [
            'show_headline', 'show_skills', 'show_education', 'show_work_experience',
            'show_links', 'show_location', 'show_contact_info'
        ]
        for f in checkbox_fields:
            val = data.get(f, None)
            # Treat explicit truthy strings as checked; anything else -> unchecked
            if val in (True, 'True', 'true', '1', 'on'):
                data[f] = 'on'
            else:
                # Unchecked checkboxes should be absent or empty
                if f in data:
                    data.pop(f)

        # If commute_radius isn't present in the POST, include the existing value
        if 'commute_radius' not in data:
            try:
                data['commute_radius'] = str(profile.commute_radius)
            except Exception:
                data['commute_radius'] = '10.0'

        form = PrivacySettingsForm(data, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Privacy settings updated successfully!')
            return redirect('seeker_privacy_settings')
    else:
        form = PrivacySettingsForm(instance=profile)
    
    return render(request, 'seeker/privacy_settings.html', {
        'form': form,
        'profile': profile
    })


def public_profile_view(request, username):
    """View for recruiters to see job seeker profiles with privacy settings applied"""
    user = get_object_or_404(User, username=username)
    
    try:
        profile = user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.error(request, "This user does not have a job seeker profile.")
        return redirect('candidate_search')
    
    # Check if the viewing user is a recruiter
    is_recruiter = request.user.is_authenticated and request.user.is_recruiter()
    is_owner = request.user.is_authenticated and request.user == user
    
    # If owner is viewing, show everything
    if is_owner:
        context = {
            'profile': profile,
            'is_owner': True,
            'show_all': True,
        }
    else:
        # Apply privacy settings for recruiters
        context = {
            'profile': profile,
            'is_owner': False,
            'show_headline': profile.show_headline,
            'show_skills': profile.show_skills,
            'show_education': profile.show_education,
            'show_work_experience': profile.show_work_experience,
            'show_links': profile.show_links,
            'show_location': profile.show_location,
            'show_contact_info': profile.show_contact_info,
        }
    
    return render(request, 'seeker/public_profile_view.html', context)

@login_required
@seeker_required
@require_POST
def update_commute_radius(request):
    """API endpoint to update user's commute radius preference"""
    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Profile not found'}, status=404)
    
    try:
        data = json.loads(request.body)
        new_radius = data.get('commute_radius')
        
        if new_radius is None:
            return JsonResponse({'success': False, 'error': 'Missing commute_radius'}, status=400)
        
        # Convert to Decimal and validate range
        new_radius = Decimal(str(new_radius))
        if new_radius < 1 or new_radius > 200:
            return JsonResponse({'success': False, 'error': 'Radius must be between 1 and 200 miles'}, status=400)
        
        profile.commute_radius = new_radius
        profile.save(update_fields=['commute_radius'])
        
        return JsonResponse({
            'success': True,
            'commute_radius': float(new_radius)
        })
    
    except (ValueError, TypeError, json.JSONDecodeError) as e:
        return JsonResponse({'success': False, 'error': f'Invalid input: {str(e)}'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': f'Server error: {str(e)}'}, status=500)

@login_required
@seeker_required
def job_recommendations(request):
    try:
        profile = request.user.jobseekerprofile
    except JobSeekerProfile.DoesNotExist:
        messages.info(request, "Please complete your profile to get recommendations.")
        return redirect('seeker_profile_create')
    
    # Get jobs not already applied to
    user_applied_job_ids = Application.objects.filter(jobseeker=request.user).values_list('job_id', flat=True)
    available_jobs = Job.objects.exclude(id__in=user_applied_job_ids).order_by('-created_at')
    
    # Calculate match scores
    recommended_jobs = []
    user_skills = set(skill.strip().lower() for skill in profile.skills.split(',') if skill.strip())
    
    for job in available_jobs:
        score = 0
        
        job_text = f"{job.title} {job.description}".lower()
        skill_matches = sum(1 for skill in user_skills if skill in job_text)
        if user_skills:
            score += (skill_matches / len(user_skills)) * 60
        
        education_score = 0
        for education in profile.education.all():
            if education.field_of_study.lower() in job_text:
                education_score += 10
            if education.degree.lower() in job_text:
                education_score += 10
        score += min(education_score, 20)
        
        experience_score = 0
        for experience in profile.work_experience.all():
            if experience.position.lower() in job_text:
                experience_score += 10
            if experience.company.lower() in job_text:
                experience_score += 10
        score += min(experience_score, 20) 

        if score > 0:
            recommended_jobs.append({
                'job': job,
                'score': min(score, 100),
                'skill_matches': skill_matches
            })
        
    
    recommended_jobs.sort(key=lambda x: x['score'], reverse=True)
    
    top_recommendations = recommended_jobs[:10]
    
    context = {
        'recommendations': top_recommendations,
        'profile': profile,
    }
    return render(request, 'seeker/job_recommendations.html', context)

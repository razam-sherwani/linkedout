import json

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Job, Application, SavedSearch, SearchMatch, SavedSearchNotification
from django.http import JsonResponse
from common.utils import recruiter_required
from .forms import JobForm, CandidateSearchForm, SavedSearchForm
from seeker.models import JobSeekerProfile
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

@login_required
def dashboard(request):
    if not request.user.is_recruiter():
        return redirect('seeker_dashboard')
    
    # Automatically check for new matches when dashboard is loaded
    # This runs the saved search check to create/update notifications
    try:
        from django.core.management import call_command
        call_command('check_saved_searches')
    except Exception as e:
        # Don't break the dashboard if check fails
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"Failed to check saved searches on dashboard load: {e}")
    
    # Get unread notifications for this recruiter
    unread_notifications = SavedSearchNotification.objects.filter(
        recruiter=request.user,
        is_read=False
    ).prefetch_related('candidates', 'saved_search')
    
    # Recalculate actual new match counts for each notification
    for notification in unread_notifications:
        saved_search = notification.saved_search
        
        # Build queryset based on search criteria
        queryset = JobSeekerProfile.objects.all()
        if saved_search.headlines:
            queryset = queryset.filter(headline__icontains=saved_search.headlines, show_headline=True)
        if saved_search.skills:
            queryset = queryset.filter(skills__icontains=saved_search.skills, show_skills=True)
        if saved_search.education_institutions:
            queryset = queryset.filter(education__institution__icontains=saved_search.education_institutions, show_education=True)
        if saved_search.education_degrees:
            queryset = queryset.filter(education__degree__icontains=saved_search.education_degrees, show_education=True)
        if saved_search.education_fields_of_study:
            queryset = queryset.filter(education__field_of_study__icontains=saved_search.education_fields_of_study, show_education=True)
        if saved_search.work_companies:
            queryset = queryset.filter(work_experience__company__icontains=saved_search.work_companies, show_work_experience=True)
        if saved_search.work_positions:
            queryset = queryset.filter(work_experience__position__icontains=saved_search.work_positions, show_work_experience=True)
        if saved_search.link_titles:
            queryset = queryset.filter(links__title__icontains=saved_search.link_titles, show_links=True)
        if saved_search.link_urls:
            queryset = queryset.filter(links__url__icontains=saved_search.link_urls, show_links=True)
        if saved_search.locations:
            queryset = queryset.filter(headline__icontains=saved_search.locations, show_location=True)
        if saved_search.projects:
            queryset = queryset.filter(headline__icontains=saved_search.projects, show_headline=True)
        
        results = queryset.distinct()
        
        # Get already reviewed candidates
        reviewed_ids = SearchMatch.objects.filter(saved_search=saved_search).values_list('candidate_id', flat=True)
        
        # Calculate actual new matches
        new_matches = results.exclude(id__in=reviewed_ids)
        notification.actual_new_count = new_matches.count()
    
    return render(request, 'recruiter/dashboard.html', {
        'notifications': unread_notifications,
    })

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

    statuses = ["applied", "review", "interview", "offer", "closed"]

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
            queryset = queryset.filter(headline__icontains=headlines, show_headline=True)
        if skills:
            queryset = queryset.filter(skills__icontains=skills, show_skills=True)
        if education_institutions:
            queryset = queryset.filter(education__institution__icontains=education_institutions, show_education=True)
        if education_degrees:
            queryset = queryset.filter(education__degree__icontains=education_degrees, show_education=True)
        if education_fields_of_study:
            queryset = queryset.filter(education__field_of_study__icontains=education_fields_of_study, show_education=True)
        if work_companies:
            queryset = queryset.filter(work_experience__company__icontains=work_companies, show_work_experience=True)
        if work_positions:
            queryset = queryset.filter(work_experience__position__icontains=work_positions, show_work_experience=True)
        if link_titles:
            queryset = queryset.filter(links__title__icontains=link_titles, show_links=True)
        if link_urls:
            queryset = queryset.filter(links__url__icontains=link_urls, show_links=True)
        if locations:
            queryset = queryset.filter(headline__icontains=locations, show_location=True)
        if projects:
            queryset = queryset.filter(headline__icontains=projects, show_headline=True)
        results = queryset.distinct()
    return render(request, 'recruiter/candidate_search.html', {'form': form, 'results': results})

@login_required
@recruiter_required
def contact_candidate(request, candidate_id):
    candidate = get_object_or_404(JobSeekerProfile, id=candidate_id)
    
    if request.method == 'POST':
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        
        if not subject or not message:
            messages.error(request, 'Subject and message are required.')
            return redirect('contact_candidate', candidate_id=candidate_id)

        full_message = f"{message}\n\n---\nSent by: {request.user.get_full_name() or request.user.username}\nFrom: LinkedOut Platform"
         
        try:
            send_mail(
                subject,
                full_message,
                settings.DEFAULT_FROM_EMAIL,
                [candidate.user.email],
                fail_silently=False,
            )

            candidate.messages_text += (
                f"\n\nFrom: {request.user.username}\n"
                f"Subject: {subject}\n"
                f"Message: {message}\n---"
            )
            candidate.save()

            messages.success(request, f'Message sent successfully to {candidate.user.username}!')
            return redirect('candidate_search')

        except Exception as e:
            messages.error(request, f'Failed to send email: {e}')
            return redirect('contact_candidate', candidate_id=candidate_id)

    return render(request, 'recruiter/contact_candidate.html', {'candidate': candidate})



@login_required
@recruiter_required
def candidate_clusters(request):
    return render(request, 'recruiter/candidate_clusters.html')


@login_required
@recruiter_required
def candidate_clusters_json(request):
    """Return JSON list of unique applicants who applied to any job for the current recruiter.

    Each item includes: id, username, display_name, lat, lng, location_address, jobs (list of {id, title, url}), profile_url
    Only include applicants with a JobSeekerProfile that has location and has allowed show_location.
    """
    # Get jobs for this recruiter
    jobs = Job.objects.filter(recruiter=request.user)
    # Get applications for those jobs
    applications = Application.objects.filter(job__in=jobs).select_related('job', 'jobseeker')

    # Map jobseeker id -> set of jobs applied
    applicants = {}

    for app in applications:
        js = app.jobseeker
        try:
            profile = js.jobseekerprofile
        except Exception:
            # skip users without profile
            continue

        # require location and permission to show location
        if not profile.location_lat or not profile.location_lng or not profile.show_location:
            continue

        entry = applicants.setdefault(js.id, {
            'id': js.id,
            'username': js.username,
            'display_name': js.get_full_name() or js.username,
            'lat': float(profile.location_lat),
            'lng': float(profile.location_lng),
            'location_address': profile.location_address or '',
            'jobs': []
        })

        entry['jobs'].append({
            'id': app.job.id,
            'title': app.job.title,
            'url': f"/recruiter/jobs/{app.job.id}/board/"  # recruiter job board URL pattern (approx)
        })

    # Build profile url using named route if available
    # The seeker public profile URL is named 'seeker_public_profile' and expects username
    from django.urls import reverse
    results = []
    for a in applicants.values():
        try:
            a['profile_url'] = reverse('seeker_public_profile', args=[a['username']])
        except Exception:
            a['profile_url'] = f"/seeker/profile/{a['username']}/"
        results.append(a)

    return JsonResponse(results, safe=False)


@login_required
@recruiter_required
def saved_searches_list(request):
    """List all saved searches for the current recruiter."""
    searches = SavedSearch.objects.filter(recruiter=request.user).order_by('-created_at')
    return render(request, 'recruiter/saved_searches_list.html', {'searches': searches})


@login_required
@recruiter_required
def saved_search_create(request):
    """Create a new saved search."""
    if request.method == 'POST':
        form = SavedSearchForm(request.POST)
        if form.is_valid():
            saved_search = form.save(commit=False)
            saved_search.recruiter = request.user
            saved_search.save()
            
            # Automatically mark current matching candidates as "reviewed"
            # so only NEW candidates appearing after this will show as "New Match"
            queryset = JobSeekerProfile.objects.all()
            
            if saved_search.headlines:
                queryset = queryset.filter(headline__icontains=saved_search.headlines, show_headline=True)
            if saved_search.skills:
                queryset = queryset.filter(skills__icontains=saved_search.skills, show_skills=True)
            if saved_search.education_institutions:
                queryset = queryset.filter(education__institution__icontains=saved_search.education_institutions, show_education=True)
            if saved_search.education_degrees:
                queryset = queryset.filter(education__degree__icontains=saved_search.education_degrees, show_education=True)
            if saved_search.education_fields_of_study:
                queryset = queryset.filter(education__field_of_study__icontains=saved_search.education_fields_of_study, show_education=True)
            if saved_search.work_companies:
                queryset = queryset.filter(work_experience__company__icontains=saved_search.work_companies, show_work_experience=True)
            if saved_search.work_positions:
                queryset = queryset.filter(work_experience__position__icontains=saved_search.work_positions, show_work_experience=True)
            if saved_search.link_titles:
                queryset = queryset.filter(links__title__icontains=saved_search.link_titles, show_links=True)
            if saved_search.link_urls:
                queryset = queryset.filter(links__url__icontains=saved_search.link_urls, show_links=True)
            if saved_search.locations:
                queryset = queryset.filter(headline__icontains=saved_search.locations, show_location=True)
            if saved_search.projects:
                queryset = queryset.filter(headline__icontains=saved_search.projects, show_headline=True)
            
            initial_matches = queryset.distinct()
            
            # Create SearchMatch records for all current matches (mark as already reviewed)
            search_matches = [
                SearchMatch(saved_search=saved_search, candidate=candidate)
                for candidate in initial_matches
            ]
            if search_matches:
                SearchMatch.objects.bulk_create(search_matches, ignore_conflicts=True)
            
            messages.success(request, f'Search "{saved_search.name}" saved successfully! {initial_matches.count()} current candidates marked as reviewed.')
            return redirect('saved_searches_list')
    else:
        # Pre-populate form with query parameters from candidate search
        initial_data = {
            'headlines': request.GET.get('headlines', ''),
            'skills': request.GET.get('skills', ''),
            'education_institutions': request.GET.get('education_institutions', ''),
            'education_degrees': request.GET.get('education_degrees', ''),
            'education_fields_of_study': request.GET.get('education_fields_of_study', ''),
            'work_companies': request.GET.get('work_companies', ''),
            'work_positions': request.GET.get('work_positions', ''),
            'link_titles': request.GET.get('link_titles', ''),
            'link_urls': request.GET.get('link_urls', ''),
            'locations': request.GET.get('locations', ''),
            'projects': request.GET.get('projects', ''),
        }
        form = SavedSearchForm(initial=initial_data)
    return render(request, 'recruiter/saved_search_form.html', {'form': form})


@login_required
@recruiter_required
def saved_search_delete(request, pk):
    """Delete a saved search."""
    saved_search = get_object_or_404(SavedSearch, pk=pk, recruiter=request.user)
    if request.method == 'POST':
        name = saved_search.name
        saved_search.delete()
        messages.success(request, f'Search "{name}" deleted successfully!')
        return redirect('saved_searches_list')
    return render(request, 'recruiter/saved_search_confirm_delete.html', {'saved_search': saved_search})


@login_required
@recruiter_required
def saved_search_results(request, pk):
    """View results of a saved search."""
    saved_search = get_object_or_404(SavedSearch, pk=pk, recruiter=request.user)
    
    # Build queryset based on saved search criteria
    queryset = JobSeekerProfile.objects.all()
    
    if saved_search.headlines:
        queryset = queryset.filter(headline__icontains=saved_search.headlines, show_headline=True)
    if saved_search.skills:
        queryset = queryset.filter(skills__icontains=saved_search.skills, show_skills=True)
    if saved_search.education_institutions:
        queryset = queryset.filter(education__institution__icontains=saved_search.education_institutions, show_education=True)
    if saved_search.education_degrees:
        queryset = queryset.filter(education__degree__icontains=saved_search.education_degrees, show_education=True)
    if saved_search.education_fields_of_study:
        queryset = queryset.filter(education__field_of_study__icontains=saved_search.education_fields_of_study, show_education=True)
    if saved_search.work_companies:
        queryset = queryset.filter(work_experience__company__icontains=saved_search.work_companies, show_work_experience=True)
    if saved_search.work_positions:
        queryset = queryset.filter(work_experience__position__icontains=saved_search.work_positions, show_work_experience=True)
    if saved_search.link_titles:
        queryset = queryset.filter(links__title__icontains=saved_search.link_titles, show_links=True)
    if saved_search.link_urls:
        queryset = queryset.filter(links__url__icontains=saved_search.link_urls, show_links=True)
    if saved_search.locations:
        queryset = queryset.filter(headline__icontains=saved_search.locations, show_location=True)
    if saved_search.projects:
        queryset = queryset.filter(headline__icontains=saved_search.projects, show_headline=True)
    
    results = queryset.distinct()
    
    # Get already reviewed candidates for this search
    reviewed_ids = SearchMatch.objects.filter(saved_search=saved_search).values_list('candidate_id', flat=True)
    
    # Don't automatically mark candidates as reviewed - they show as "New Match"
    # Don't automatically mark notifications as read either - let user control this
    
    return render(request, 'recruiter/saved_search_results.html', {
        'saved_search': saved_search,
        'results': results,
        'reviewed_ids': list(reviewed_ids)
    })


@login_required
@recruiter_required
@require_POST
def mark_candidates_reviewed(request, pk):
    """Mark all current candidates in a saved search as reviewed."""
    saved_search = get_object_or_404(SavedSearch, pk=pk, recruiter=request.user)
    
    # Build queryset based on saved search criteria (same as saved_search_results)
    queryset = JobSeekerProfile.objects.all()
    
    if saved_search.headlines:
        queryset = queryset.filter(headline__icontains=saved_search.headlines, show_headline=True)
    if saved_search.skills:
        queryset = queryset.filter(skills__icontains=saved_search.skills, show_skills=True)
    if saved_search.education_institutions:
        queryset = queryset.filter(education__institution__icontains=saved_search.education_institutions, show_education=True)
    if saved_search.education_degrees:
        queryset = queryset.filter(education__degree__icontains=saved_search.education_degrees, show_education=True)
    if saved_search.education_fields_of_study:
        queryset = queryset.filter(education__field_of_study__icontains=saved_search.education_fields_of_study, show_education=True)
    if saved_search.work_companies:
        queryset = queryset.filter(work_experience__company__icontains=saved_search.work_companies, show_work_experience=True)
    if saved_search.work_positions:
        queryset = queryset.filter(work_experience__position__icontains=saved_search.work_positions, show_work_experience=True)
    if saved_search.link_titles:
        queryset = queryset.filter(links__title__icontains=saved_search.link_titles, show_links=True)
    if saved_search.link_urls:
        queryset = queryset.filter(links__url__icontains=saved_search.link_urls, show_links=True)
    if saved_search.locations:
        queryset = queryset.filter(headline__icontains=saved_search.locations, show_location=True)
    if saved_search.projects:
        queryset = queryset.filter(headline__icontains=saved_search.projects, show_headline=True)
    
    results = queryset.distinct()
    
    # Get already reviewed candidates
    reviewed_ids = SearchMatch.objects.filter(saved_search=saved_search).values_list('candidate_id', flat=True)
    
    # Mark all current results as reviewed
    new_matches = [
        SearchMatch(saved_search=saved_search, candidate=candidate)
        for candidate in results if candidate.id not in reviewed_ids
    ]
    
    if new_matches:
        SearchMatch.objects.bulk_create(new_matches, ignore_conflicts=True)
        marked_count = len(new_matches)
    else:
        marked_count = 0
    
    # Also mark related notifications as read
    SavedSearchNotification.objects.filter(
        saved_search=saved_search,
        recruiter=request.user,
        is_read=False
    ).update(is_read=True)
    
    return JsonResponse({
        'success': True,
        'marked_count': marked_count,
        'message': f'{marked_count} candidate(s) marked as reviewed'
    })

@login_required
@recruiter_required
def candidate_recommendations(request, job_id):
    job = get_object_or_404(Job, id=job_id, recruiter=request.user)
    applied_candidate_ids = Application.objects.filter(job=job).values_list('jobseeker_id', flat=True)
    candidates = JobSeekerProfile.objects.exclude(user_id__in=applied_candidate_ids)

    print(f"\n=== DEBUG INFO ===")
    print(f"Job: {job.title}")
    print(f"Total seekers in database: {JobSeekerProfile.objects.count()}")
    print(f"Applied candidate IDs: {list(applied_candidate_ids)}")
    print(f"Available candidates to check: {candidates.count()}")
    print(f"Candidate usernames: {[c.user.username for c in candidates]}")
    print("==================\n")

    recommended_candidates = []
    recommended_candidates = []
    job_text = f"{job.title} {job.description}".lower()
    job_keywords = set(word.strip().lower() for word in job_text.split() if len(word) > 3)

    for candidate in candidates:
        score = 0
        skill_match = 0

        print(f"\n--- Checking candidate: {candidate.user.username} ---")
        print(f"Candidate skills: {candidate.skills}")

        if candidate.skills:
            candidate_skills = [skill.strip().lower() for skill in candidate.skills.split(',') if skill.strip()]
            print(f"Parsed skills: {candidate_skills}")
            
            if candidate_skills:
                # Check each skill
                for skill in candidate_skills:
                    if skill in job_text:
                        skill_match += 1
                        print(f"  ✓ Matched: {skill}")
                    else:
                        print(f"  ✗ No match: {skill}")

                ratio = skill_match/max(len(candidate_skills), 1)
                skill_count = min(skill_match * 10, 30)
                score += (ratio * 30) + skill_count

        # FIX: Move these OUTSIDE the if candidate.skills block
        education_score = 0
        for education in candidate.education.all():
            if education.field_of_study and education.field_of_study.lower() in job_text:
                education_score += 10
            if education.degree and education.degree.lower() in job_text:
                education_score += 10
        score += min(education_score, 20)

        experience_score = 0
        for experience in candidate.work_experience.all():
            if experience.position and experience.position.lower() in job_text:
                experience_score += 10
            if experience.description:
                exp_words = set(experience.description.lower().split())
                job_keywords = set(word.strip().lower() for word in job_text.split() if len(word) > 3)
                if exp_words.intersection(job_keywords):
                    experience_score += 10
        score += min(experience_score, 20)

        print(f"Final score: {score}")

        if score > 0:
            recommended_candidates.append({
                'candidate': candidate,
                'score': min(score, 100),
                'skill_matches': skill_match
            })

    recommended_candidates.sort(key=lambda x: x['score'], reverse=True)
    top_candidates = recommended_candidates[:10]

    print(f"\n=== Total candidates found: {len(top_candidates)} ===")

    context = {
        'job': job,
        'recommendations': top_candidates,
    }
    return render(request, 'recruiter/candidate_recommendations.html', context)

from django.db import models
from django.conf import settings

# Create your models here.

class SavedSearch(models.Model):
    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='saved_searches'
    )
    name = models.CharField(max_length=255, help_text="Name for this search")
    
    # Search criteria fields - matching CandidateSearchForm
    headlines = models.CharField(max_length=255, blank=True)
    skills = models.CharField(max_length=255, blank=True)
    education_institutions = models.CharField(max_length=255, blank=True)
    education_degrees = models.CharField(max_length=255, blank=True)
    education_fields_of_study = models.CharField(max_length=255, blank=True)
    work_companies = models.CharField(max_length=255, blank=True)
    work_positions = models.CharField(max_length=255, blank=True)
    link_titles = models.CharField(max_length=255, blank=True)
    link_urls = models.CharField(max_length=255, blank=True)
    locations = models.CharField(max_length=255, blank=True)
    projects = models.CharField(max_length=255, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.recruiter.username}"


class SearchMatch(models.Model):
    """Tracks which candidates have been viewed for a saved search"""
    saved_search = models.ForeignKey(SavedSearch, on_delete=models.CASCADE, related_name='matches')
    candidate = models.ForeignKey(
        'seeker.JobSeekerProfile',
        on_delete=models.CASCADE,
        related_name='search_matches'
    )
    viewed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['saved_search', 'candidate'],
                name='unique_search_match'
            )
        ]
    
    def __str__(self):
        return f"{self.saved_search.name} -> {self.candidate.user.username}"


class SavedSearchNotification(models.Model):
    """Stores notifications about new matches for saved searches"""
    saved_search = models.ForeignKey(SavedSearch, on_delete=models.CASCADE, related_name='notifications')
    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='search_notifications'
    )
    new_match_count = models.IntegerField(default=0)
    candidates = models.ManyToManyField(
        'seeker.JobSeekerProfile',
        related_name='notifications'
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.saved_search.name}: {self.new_match_count} new matches"
    
    def mark_as_read(self):
        """Mark this notification as read"""
        self.is_read = True
        self.save()


class Job(models.Model):
    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='jobs'
    )
    title = models.CharField(max_length=255)
    description = models.TextField()

    location_lat = models.DecimalField(max_digits=9, decimal_places=6, blank=True)
    location_lng = models.DecimalField(max_digits=9, decimal_places=6, blank=True)
    location_address = models.CharField(max_length=255)

    salary_min = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    remote = models.BooleanField(default=False)
    visa_sponsorship = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Application(models.Model):
    STATUS_CHOICES = [
        ("applied", "Applied"),
        ("review", "Review"),
        ("interview", "Interview"),
        ("offer", "Offer"),
        ("closed", "Closed"),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    jobseeker = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="applications"
    )
    cover_letter = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="applied")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["job", "jobseeker"], name="unique_job_application")
        ]

    def __str__(self):
        return f"{self.jobseeker} → {self.job} ({self.status})"

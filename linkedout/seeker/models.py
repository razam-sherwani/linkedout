from django.db import models
from django.conf import settings

class JobSeekerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    headline = models.CharField(max_length=200, blank=True)
    skills = models.TextField(blank=True, help_text="Comma-separated list of skills")
    messages_text = models.TextField(blank=True, default="")

    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    location_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_address = models.CharField(max_length=255, blank=True)
    # Preferred commute radius in miles for job filtering and map display
    commute_radius = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=10.00,
        help_text='Preferred commute radius in miles'
    )

    # Privacy Settings
    show_headline = models.BooleanField(default=True, help_text="Show headline to recruiters")
    show_skills = models.BooleanField(default=True, help_text="Show skills to recruiters")
    show_education = models.BooleanField(default=True, help_text="Show education to recruiters")
    show_work_experience = models.BooleanField(default=True, help_text="Show work experience to recruiters")
    show_links = models.BooleanField(default=True, help_text="Show profile links to recruiters")
    show_location = models.BooleanField(default=True, help_text="Show location to recruiters")
    show_contact_info = models.BooleanField(default=True, help_text="Show contact information to recruiters")

    def has_location(self) -> bool:
        return self.location_lat is not None and self.location_lng is not None

class Education(models.Model):
    profile = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='education')
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=200)
    field_of_study = models.CharField(max_length=200, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.degree} from {self.institution}"

class WorkExperience(models.Model):
    profile = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='work_experience')
    company = models.CharField(max_length=200)
    position = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.position} at {self.company}"

class ProfileLink(models.Model):
    LINK_TYPES = [
        ('linkedin', 'LinkedIn'),
        ('github', 'GitHub'),
        ('portfolio', 'Portfolio'),
        ('website', 'Website'),
        ('other', 'Other'),
    ]

    profile = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='links')
    link_type = models.CharField(max_length=20, choices=LINK_TYPES)
    url = models.URLField()
    title = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.get_link_type_display()}: {self.url}"

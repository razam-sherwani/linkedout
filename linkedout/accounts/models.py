from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    USER_TYPE_CHOICES = [
        ('RECRUITER', 'Recruiter'),
        ('JOB_SEEKER', 'Job Seeker'),
    ]

    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES,
        null=True,
        blank=True
    )

    company = models.CharField(max_length=100, blank=True, null=True)

    def is_recruiter(self):
        return self.user_type == 'RECRUITER'

    def is_job_seeker(self):
        return self.user_type == 'JOB_SEEKER'

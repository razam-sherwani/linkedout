from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from recruiter.models import Job
from decimal import Decimal
from common import utils

import random

class Command(BaseCommand):
    help = "Populate the database with example recruiter users and job postings"

    def handle(self, *args, **kwargs):
        User = get_user_model()

        job_titles = [
            "Software Engineer",
            "Data Scientist",
            "Frontend Developer",
            "Backend Developer",
            "DevOps Engineer",
            "QA Analyst",
            "Mobile App Developer",
            "Cloud Architect",
            "AI Researcher",
            "Full Stack Engineer",
        ]

        descriptions = [
            "We are looking for a passionate engineer to join our team.",
            "Exciting opportunity to work with cutting-edge technologies.",
            "Join a fast-growing startup and make an impact.",
            "Collaborate with cross-functional teams to deliver scalable products.",
            "Be part of an innovative company driving the future of tech.",
        ]

        recruiters = []
        for i in range(5):
            username = f"recruiter{i+1}"
            email = f"{username}@example.com"
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": email, "user_type": "RECRUITER"}
            )
            if created:
                user.set_password("testpassword")
                user.save()
            recruiters.append(user)

        # Create jobs
        for i in range(20):
            loc = utils.gen_fake_location()
            Job.objects.create(
                title=random.choice(job_titles),
                recruiter=random.choice(recruiters),
                description=random.choice(descriptions),
                location_address=loc.address,
                location_lat=loc.latitude,
                location_lng=loc.longitude,
                salary_min=Decimal(random.randint(60000, 90000)),
                salary_max=Decimal(random.randint(100000, 150000)),
                remote=random.choice([True, False]),
                visa_sponsorship=random.choice([True, False]),
            )
            self.stdout.write(self.style.SUCCESS(f"populated data for job {i}"))

        self.stdout.write(
            self.style.SUCCESS("Successfully populated recruiters and 20 example job postings.")
        )

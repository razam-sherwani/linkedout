from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from seeker.models import JobSeekerProfile, Education, WorkExperience, ProfileLink
from common import utils

import random

class Command(BaseCommand):
    help = "Populate the database with example job seeker users and profiles"

    def handle(self, *args, **kwargs):
        User = get_user_model()
        skills_list = [
            "Python, Django, REST",
            "JavaScript, React, Node.js",
            "Java, Spring Boot, SQL",
            "C++, Qt, Embedded",
            "Go, Microservices, Docker",
            "Ruby, Rails, PostgreSQL",
            "Swift, iOS, UIKit",
            "PHP, Laravel, MySQL",
            "Kotlin, Android, Firebase",
            "TypeScript, Angular, AWS"
        ]
        headlines = [
            "Backend Developer",
            "Frontend Engineer",
            "Full Stack Developer",
            "Embedded Systems Engineer",
            "DevOps Specialist",
            "Mobile App Developer",
            "Data Scientist",
            "QA Engineer",
            "Cloud Architect",
            "Software Engineer"
        ]
        institutions = ["MIT", "Stanford", "Harvard", "CMU", "Berkeley", "Oxford", "Cambridge", "Toronto", "ETH Zurich", "Imperial"]
        degrees = ["BSc Computer Science", "MSc Software Engineering", "PhD AI", "BEng Electrical", "MSc Data Science", "BSc Mathematics", "MSc Cybersecurity", "BSc Physics", "MSc Robotics", "BSc Information Systems"]
        companies = ["Google", "Amazon", "Facebook", "Apple", "Microsoft", "Tesla", "IBM", "Intel", "Netflix", "Uber"]
        positions = ["Software Engineer", "Developer", "QA Analyst", "DevOps Engineer", "Data Scientist", "Mobile Developer", "Cloud Engineer", "Embedded Engineer", "Frontend Developer", "Backend Developer"]
        link_types = ["linkedin", "github", "portfolio", "website", "other"]

        for i in range(10):
            username = f"seeker{i+1}"
            # email = f"{username}@example.com"
            # hardcode all seekers to have demoer's email
            email = f"dairavefons+{username}@gmail.com"
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": email, "user_type": "JOB_SEEKER"}
            )
            if created:
                user.set_password("testpassword")
                user.save()


            loc = utils.gen_fake_location()
            profile, _ = JobSeekerProfile.objects.get_or_create(
                user=user,
                defaults={
                    "headline": headlines[i],
                    "skills": skills_list[i],
                    "location_address": loc.address,
                    "location_lat": loc.latitude,
                    "location_lng": loc.longitude,
                }
            )
            # Add education
            Education.objects.create(
                profile=profile,
                institution=institutions[i],
                degree=degrees[i],
                field_of_study="Computer Science",
                start_date="2015-09-01",
                end_date="2019-06-01",
                description=f"Studied at {institutions[i]}"
            )
            # Add work experience
            WorkExperience.objects.create(
                profile=profile,
                company=companies[i],
                position=positions[i],
                start_date="2019-07-01",
                end_date="2022-08-01",
                description=f"Worked as {positions[i]} at {companies[i]}",
                is_current=False
            )
            # Add link
            ProfileLink.objects.create(
                profile=profile,
                link_type=random.choice(link_types),
                url=f"https://example.com/{username}",
                title=f"{username}'s profile"
            )
            self.stdout.write(self.style.SUCCESS(f"populated data for {username}"))

        self.stdout.write(self.style.SUCCESS("Successfully populated 10 example job seeker users and profiles."))

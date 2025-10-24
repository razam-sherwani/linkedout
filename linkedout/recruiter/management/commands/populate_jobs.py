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
            "We are looking for a passionate Software Engineer with strong Python, Django, and JavaScript skills. Experience with React, Node.js, and REST APIs is essential. Must be proficient in Git, database design (PostgreSQL/MySQL), and Agile methodologies. Knowledge of Docker and CI/CD pipelines is a plus.",
            
            "Exciting opportunity for a Full Stack Developer to work with cutting-edge technologies including React, Vue.js, TypeScript, Python, Flask, and FastAPI. Strong experience with AWS, Azure, or GCP required. Familiarity with Kubernetes, microservices architecture, and GraphQL highly valued. Must have excellent problem-solving skills.",
            
            "Join our fast-growing startup as a Backend Engineer! We need expertise in Python, Java, or Go. Experience with Django, Spring Boot, or similar frameworks required. Strong knowledge of SQL and NoSQL databases (MongoDB, Redis). Understanding of system design, scalability, and performance optimization crucial. Docker and Kubernetes experience preferred.",
            
            "Looking for a Frontend Developer to collaborate with cross-functional teams. Must be expert in JavaScript, HTML5, CSS3, React, and Redux. Experience with TypeScript, Webpack, and modern build tools required. Knowledge of UI/UX principles, responsive design, and accessibility standards essential. Familiarity with Tailwind CSS or Material-UI is a plus.",
            
            "Be part of an innovative company as a DevOps Engineer driving the future of tech! Required skills: AWS/Azure/GCP, Terraform, Ansible, Jenkins, GitLab CI/CD, Docker, Kubernetes. Strong scripting skills in Python, Bash, or PowerShell. Experience with monitoring tools (Prometheus, Grafana), logging (ELK stack), and infrastructure as code. Linux administration expertise required.",
            
            "Senior Data Engineer needed! Proficiency in Python, SQL, Apache Spark, and Airflow required. Experience with data warehousing (Snowflake, Redshift), ETL pipelines, and big data technologies. Strong knowledge of Pandas, NumPy, and data modeling. Familiarity with machine learning frameworks (TensorFlow, PyTorch) is beneficial.",
            
            "Mobile Developer position available! Expert-level Swift and Kotlin skills required. Experience with iOS and Android native development, RESTful APIs, and mobile architecture patterns (MVVM, Clean Architecture). Knowledge of Firebase, push notifications, and app store deployment processes. Experience with React Native or Flutter is a plus.",
            
            "Machine Learning Engineer role open! Strong Python skills required with expertise in TensorFlow, PyTorch, Scikit-learn, and Keras. Experience with NLP, computer vision, or deep learning projects. Knowledge of MLOps, model deployment, and cloud ML services (SageMaker, Vertex AI). Strong mathematics and statistics background needed.",
            
            "Cloud Architect position! Expertise in AWS, Azure, or GCP required. Strong knowledge of serverless architectures, Lambda functions, API Gateway, and cloud-native design patterns. Experience with Terraform, CloudFormation, and multi-cloud strategies. Understanding of security best practices, IAM, and compliance frameworks essential.",
            
            "Quality Assurance Engineer needed! Strong experience with automated testing frameworks (Selenium, Cypress, Jest). Proficiency in Python, JavaScript, or Java for test automation. Knowledge of API testing (Postman, REST Assured), performance testing (JMeter), and CI/CD integration. Experience with Agile/Scrum methodologies required.",
        ]

        recruiters = []
        for i in range(10):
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

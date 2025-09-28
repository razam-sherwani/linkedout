from django import forms
from .models import Job

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            'title', 'description', 'location',
            'salary_min', 'salary_max', 'remote', 'visa_sponsorship'
        ]

class CandidateSearchForm(forms.Form):
    headlines = forms.CharField(required=False, label="Headlines")
    skills = forms.CharField(required=False, label="Skills")
    education_institutions = forms.CharField(required=False, label="Education Institutions")
    education_degrees = forms.CharField(required=False, label="Degrees")
    education_fields_of_study = forms.CharField(required=False, label="Fields of Study")
    work_companies = forms.CharField(required=False, label="Companies")
    work_positions = forms.CharField(required=False, label="Positions")
    link_titles = forms.CharField(required=False, label="Link Titles")
    link_urls = forms.CharField(required=False, label="Link URLs")
    locations = forms.CharField(required=False, label="Locations")
    projects = forms.CharField(required=False, label="Projects (keywords)")

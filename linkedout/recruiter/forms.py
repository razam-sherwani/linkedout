from django import forms
from .models import Job, SavedSearch

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            'title', 'description', 'location_lat', 'location_lng', 'location_address',
            'salary_min', 'salary_max', 'remote', 'visa_sponsorship'
        ]
        labels = {
            'title': 'Job Title',
            'description': 'Description',
            'location_address': 'Location (text)',
            'location_lat': 'Latitude',
            'location_lng': 'Longitude',
            'salary_min': 'Minimum Salary',
            'salary_max': 'Maximum Salary',
            'remote': 'Remote Option',
            'visa_sponsorship': 'Visa Sponsorship Available'
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Backend Engineer'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe the job...'}),
            # see seeker/forms.py for why this is readonly
            'location_address': forms.TextInput(attrs={'placeholder': 'e.g. Atlanta, GA or Remote', 'readonly': True}),
            'location_lat': forms.NumberInput(attrs={'step': '0.000001', 'placeholder': 'e.g. 33.7756'}),
            'location_lng': forms.NumberInput(attrs={'step': '0.000001', 'placeholder': 'e.g. -84.3963'}),
            'salary_min': forms.NumberInput(attrs={'placeholder': 'e.g. 70000'}),
            'salary_max': forms.NumberInput(attrs={'placeholder': 'e.g. 120000'}),
            'remote': forms.CheckboxInput(),
            'visa_sponsorship': forms.CheckboxInput(),
        }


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


class SavedSearchForm(forms.ModelForm):
    class Meta:
        model = SavedSearch
        fields = [
            'name', 'headlines', 'skills', 'education_institutions',
            'education_degrees', 'education_fields_of_study', 'work_companies',
            'work_positions', 'link_titles', 'link_urls', 'locations', 'projects'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Senior Python Developers in NYC'}),
            'headlines': forms.TextInput(attrs={'placeholder': 'e.g. Software Engineer'}),
            'skills': forms.TextInput(attrs={'placeholder': 'e.g. Python, Django'}),
            'education_institutions': forms.TextInput(attrs={'placeholder': 'e.g. MIT'}),
            'education_degrees': forms.TextInput(attrs={'placeholder': 'e.g. Bachelor'}),
            'education_fields_of_study': forms.TextInput(attrs={'placeholder': 'e.g. Computer Science'}),
            'work_companies': forms.TextInput(attrs={'placeholder': 'e.g. Google'}),
            'work_positions': forms.TextInput(attrs={'placeholder': 'e.g. Software Engineer'}),
            'link_titles': forms.TextInput(attrs={'placeholder': 'e.g. GitHub'}),
            'link_urls': forms.TextInput(attrs={'placeholder': 'e.g. github.com'}),
            'locations': forms.TextInput(attrs={'placeholder': 'e.g. New York'}),
            'projects': forms.TextInput(attrs={'placeholder': 'e.g. Machine Learning'}),
        }

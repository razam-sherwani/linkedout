from django import forms
from .models import Job

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            'title', 'description', 'location',
            'salary_min', 'salary_max', 'remote', 'visa_sponsorship'
        ]

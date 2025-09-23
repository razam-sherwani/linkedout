from django import forms
from django.forms import inlineformset_factory
from .models import JobSeekerProfile, Education, WorkExperience, ProfileLink
from recruiter.models import Job

class JobSeekerProfileForm(forms.ModelForm):
    skills = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'e.g. Python, JavaScript, Project Management'}),
        required=False,
        help_text="Enter your skills separated by commas"
    )

    class Meta:
        model = JobSeekerProfile
        fields = ['headline', 'skills']
        widgets = {
            'headline': forms.TextInput(attrs={'placeholder': 'e.g. Software Engineer | Full-Stack Developer'}),
        }

class EducationForm(forms.ModelForm):
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=False)

    class Meta:
        model = Education
        fields = ['institution', 'degree', 'field_of_study', 'start_date', 'end_date', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class WorkExperienceForm(forms.ModelForm):
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=False)

    class Meta:
        model = WorkExperience
        fields = ['company', 'position', 'start_date', 'end_date', 'description', 'is_current']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class ProfileLinkForm(forms.ModelForm):
    class Meta:
        model = ProfileLink
        fields = ['link_type', 'url', 'title']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Optional title for the link'}),
        }

# Inline formsets for managing multiple education, work experience, and links
EducationFormSet = inlineformset_factory(
    JobSeekerProfile, Education,
    form=EducationForm,
    extra=1,
    can_delete=True
)

WorkExperienceFormSet = inlineformset_factory(
    JobSeekerProfile, WorkExperience,
    form=WorkExperienceForm,
    extra=1,
    can_delete=True
)

ProfileLinkFormSet = inlineformset_factory(
    JobSeekerProfile, ProfileLink,
    form=ProfileLinkForm,
    extra=1,
    can_delete=True
)

class JobSearchForm(forms.Form):
    title = forms.CharField(
        max_length=200, 
        required=False, 
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. Software Engineer, Marketing Manager...',
            'class': 'form-control'
        })
    )
    
    skills = forms.CharField(
        max_length=500, 
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. Python, React, Project Management...',
            'class': 'form-control'
        })
    )
    
    location = forms.CharField(
        max_length=100, 
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. San Francisco, CA or Remote',
            'class': 'form-control'
        })
    )
    
    salary_min = forms.DecimalField(
        required=False, 
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'placeholder': 'e.g. 75000',
            'class': 'form-control'
        })
    )
    
    remote_type = forms.BooleanField(
        required=False, 
        label='Remote Work Available',
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    visa_sponsorship = forms.BooleanField(
        required=False, 
        label='Visa Sponsorship Available',
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
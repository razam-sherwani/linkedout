from django import forms
from django.forms import inlineformset_factory
from .models import JobSeekerProfile, Education, WorkExperience, ProfileLink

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
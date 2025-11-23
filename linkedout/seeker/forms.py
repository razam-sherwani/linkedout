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
        fields = ['headline', 'skills', 'location_lat', 'location_lng', 'location_address', 'commute_radius']
        labels = {
            'headline' : 'Headline',
            'skills' : 'Skills',
            'location_lat' : 'Latitude',
            'location_lng' : 'Longitude',
            'location_address' : 'Address (optional)',
            'commute_radius': 'Preferred Commute Radius (miles)',
        }
        widgets = {
            'headline': forms.TextInput(attrs={'placeholder': 'e.g. Software Engineer | Full-Stack Developer'}),
            'location_lat' : forms.NumberInput(attrs={'step': '0.000001', 'placeholder': 'e.g. 33.7756'}),
            'location_lng' : forms.NumberInput(attrs={'step': '0.000001', 'placeholder': 'e.g. -84.3963'}),
            # user should never manually edit the address, it should only come from geocoding
            'location_address': forms.TextInput(attrs={'placeholder': '123 Main St, Atlanta GA', 'readonly': True}),
            'commute_radius': forms.NumberInput(attrs={'step': '0.1', 'min': '1', 'max': '200'}),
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


class PrivacySettingsForm(forms.ModelForm):
    class Meta:
        model = JobSeekerProfile
        fields = [
            'show_headline',
            'show_skills',
            'show_education',
            'show_work_experience',
            'show_links',
            'show_location',
            'show_contact_info',
            'commute_radius',
        ]
        labels = {
            'show_headline': 'Show Headline',
            'show_skills': 'Show Skills',
            'show_education': 'Show Education',
            'show_work_experience': 'Show Work Experience',
            'show_links': 'Show Profile Links',
            'show_location': 'Show Location',
            'show_contact_info': 'Show Contact Information',
            'commute_radius': 'Preferred Commute Radius (miles)'
        }
        widgets = {
            'show_headline': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'show_skills': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'show_education': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'show_work_experience': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'show_links': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'show_location': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'show_contact_info': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'commute_radius': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '1', 'max': '200'}),
        }
        help_texts = {
            'show_headline': 'Allow recruiters to see your professional headline',
            'show_skills': 'Allow recruiters to see your skills',
            'show_education': 'Allow recruiters to see your education history',
            'show_work_experience': 'Allow recruiters to see your work experience',
            'show_links': 'Allow recruiters to see your external profile links',
            'show_location': 'Allow recruiters to see your location',
            'show_contact_info': 'Allow recruiters to see your email and contact information',
            'commute_radius': 'How far you are willing to commute in miles. Used for job filtering and map display.'
        }

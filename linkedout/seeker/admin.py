from django.contrib import admin
from .models import JobSeekerProfile, Education, WorkExperience, ProfileLink
from import_export import resources
from import_export.admin import ImportExportModelAdmin

class EducationInline(admin.TabularInline):
    model = Education
    extra = 0

class WorkExperienceInline(admin.TabularInline):
    model = WorkExperience
    extra = 0

class ProfileLinkInline(admin.TabularInline):
    model = ProfileLink
    extra = 0

@admin.register(JobSeekerProfile)
class JobSeekerProfileAdmin(ImportExportModelAdmin):
    list_display = ['user', 'headline']
    list_filter = ['user__date_joined']
    search_fields = ['user__username', 'user__email', 'headline']
    inlines = [EducationInline, WorkExperienceInline, ProfileLinkInline]

@admin.register(Education)
class EducationAdmin(ImportExportModelAdmin):
    list_display = ['profile', 'degree', 'institution', 'start_date', 'end_date']
    list_filter = ['start_date', 'institution']
    search_fields = ['profile__user__username', 'degree', 'institution']

@admin.register(WorkExperience)
class WorkExperienceAdmin(ImportExportModelAdmin):
    list_display = ['profile', 'position', 'company', 'start_date', 'end_date', 'is_current']
    list_filter = ['start_date', 'is_current', 'company']
    search_fields = ['profile__user__username', 'position', 'company']

@admin.register(ProfileLink)
class ProfileLinkAdmin(ImportExportModelAdmin):
    list_display = ['profile', 'link_type', 'title', 'url']
    list_filter = ['link_type']
    search_fields = ['profile__user__username', 'title', 'url']



class JobSeekerProfileResource(resources.ModelResource):

    class Meta:
        model = JobSeekerProfile


class EducationResource(resources.ModelResource):

    class Meta:
        model = Education

class WorkExperienceResource(resources.ModelResource):

    class Meta:
        model = WorkExperience


class ProfileLinkResource(resources.ModelResource):

    class Meta:
        model = ProfileLink



















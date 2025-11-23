from django.contrib import admin
from .models import Job, Application, SavedSearch, SearchMatch, SavedSearchNotification
from import_export import resources
from import_export.admin import ImportExportModelAdmin

# Register your models here.

class JobResource(resources.ModelResource):

    class Meta:
        model = Job


class ApplicationResource(resources.ModelResource):

    class Meta:
        model = Application


@admin.register(Job)
class JobAdmin(ImportExportModelAdmin):
    resource = JobResource


@admin.register(Application)
class ApplicationAdmin(ImportExportModelAdmin):
    resource = ApplicationResource


@admin.register(SavedSearch)
class SavedSearchAdmin(admin.ModelAdmin):
    list_display = ('name', 'recruiter', 'created_at')
    list_filter = ('created_at', 'recruiter')
    search_fields = ('name', 'recruiter__username', 'skills', 'work_companies')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(SearchMatch)
class SearchMatchAdmin(admin.ModelAdmin):
    list_display = ('saved_search', 'candidate', 'viewed_at')
    list_filter = ('viewed_at', 'saved_search')
    search_fields = ('saved_search__name', 'candidate__user__username')
    readonly_fields = ('viewed_at',)


@admin.register(SavedSearchNotification)
class SavedSearchNotificationAdmin(admin.ModelAdmin):
    list_display = ('saved_search', 'recruiter', 'new_match_count', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at', 'recruiter')
    search_fields = ('saved_search__name', 'recruiter__username')
    readonly_fields = ('created_at',)
    filter_horizontal = ('candidates',)












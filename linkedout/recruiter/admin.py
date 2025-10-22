from django.contrib import admin
from .models import Job, Application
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











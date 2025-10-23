from django.contrib import admin
from .models import User
from import_export import resources
from import_export.admin import ImportExportModelAdmin



class UserResource(resources.ModelResource):
    class Meta:
        model = User


# Register your models here.
@admin.register(User)
class UserAdmin(ImportExportModelAdmin):
    resource_class = UserResource


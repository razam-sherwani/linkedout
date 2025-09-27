from django.core.exceptions import PermissionDenied

def recruiter_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_recruiter():
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def seeker_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_job_seeker():
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return _wrapped_view
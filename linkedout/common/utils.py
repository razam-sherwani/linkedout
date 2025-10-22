from django.core.exceptions import PermissionDenied
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
from geopy.location import Location
from functools import partial
import random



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


# sample locations used in populate_* commands
locations = [
    "San Francisco, CA",
    "New York, NY",
    "Atlanta, GA",
]

# need to use rate limiting to avoid getting banned by nominatim
locator = Nominatim(user_agent="gt2340project-00")


def geocode(*args, **kwargs) -> Location:
    geocode = RateLimiter(locator.geocode, min_delay_seconds=1)
    # increase timeout
    geocode = partial(geocode, timeout=5)
    return geocode(*args, **kwargs)

def reverse_geocode(*args, **kwargs) -> Location:
    reverse_geocode = RateLimiter(locator.reverse, min_delay_seconds=1)
    reverse_geocode = partial(reverse_geocode, timeout=5)
    return reverse_geocode(*args, **kwargs)


def perturb_coords(lat: float, lng: float) -> (float, float):
    perturb = lambda x: x + random.random() / 10
    return (perturb(lat), perturb(lng))


def gen_fake_location() -> Location:
    base_loc = random.choice(locations)
    coords = geocode(base_loc)
    coords = perturb_coords(coords.latitude, coords.longitude)
    loc = reverse_geocode(coords) # get the actual location for the perturbed coords
    return loc


from hashlib import sha256

from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET, require_POST

from .forms import CustomerProfileForm, CustomerRegistrationForm

ATTEMPT_LIMIT = 15
ATTEMPT_WINDOW_SECONDS = 300


def profile_data(user):
    return {'username': user.get_username(), 'email': user.email}


def too_many_attempts(request, action):
    address = request.META.get('REMOTE_ADDR', '')
    address_hash = sha256(address.encode()).hexdigest()
    key = f'accounts:{action}:{address_hash}'
    if cache.add(key, 1, ATTEMPT_WINDOW_SECONDS):
        return False
    try:
        return cache.incr(key) > ATTEMPT_LIMIT
    except ValueError:
        cache.add(key, 1, ATTEMPT_WINDOW_SECONDS)
        return False


def form_errors(form):
    return JsonResponse({'errors': {
        name: [str(message) for message in errors]
        for name, errors in form.errors.items()
    }}, status=400)


def rate_limited():
    return JsonResponse(
        {'errors': {'__all__': ['Too many attempts. Try again in a few minutes.']}},
        status=429,
        headers={'Retry-After': str(ATTEMPT_WINDOW_SECONDS)},
    )


@require_GET
@never_cache
def profile(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'sign_in_required'}, status=401)
    return JsonResponse(profile_data(request.user))


@require_POST
@csrf_protect
@never_cache
def update_profile(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'sign_in_required'}, status=401)
    if too_many_attempts(request, 'update-profile'):
        return rate_limited()

    form = CustomerProfileForm(request.POST, instance=request.user)
    if not form.is_valid():
        return form_errors(form)
    try:
        with transaction.atomic():
            user = form.save(commit=False)
            user.save(update_fields=['username', 'email'])
    except IntegrityError:
        form.add_error('username', 'Choose a different username.')
        return form_errors(form)
    return JsonResponse(profile_data(user))


@require_POST
@csrf_protect
@never_cache
def register(request):
    if request.user.is_authenticated:
        return JsonResponse({'error': 'already_signed_in'}, status=409)
    if too_many_attempts(request, 'register'):
        return rate_limited()

    form = CustomerRegistrationForm(request.POST)
    if not form.is_valid():
        return form_errors(form)
    try:
        with transaction.atomic():
            user = form.save()
    except IntegrityError:
        form.add_error('username', 'Choose a different username.')
        return form_errors(form)
    login(request, user)
    return JsonResponse(profile_data(user), status=201)


@require_POST
@csrf_protect
@never_cache
def sign_in(request):
    if request.user.is_authenticated:
        return JsonResponse({'error': 'already_signed_in'}, status=409)
    if too_many_attempts(request, 'sign-in'):
        return rate_limited()

    form = AuthenticationForm(request, data=request.POST)
    if not form.is_valid():
        return form_errors(form)
    user = form.get_user()
    login(request, user)
    return JsonResponse(profile_data(user))


@require_POST
@csrf_protect
@never_cache
def sign_out(request):
    logout(request)
    return JsonResponse({'signed_out': True})

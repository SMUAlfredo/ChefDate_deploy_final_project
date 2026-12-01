from django.http import JsonResponse
from django.views.decorators.http import require_POST

from catalog.models import Chef

from .json_request import read_json_object
from .pricing import GuestCountPricingError, calculate_booking_price, serialize_add_on_charges
from .quote_forms import QuoteForm


@require_POST
def quote_booking(request):
    # Return a server-calculated price breakdown without creating a booking.
    data = read_json_object(request)
    if isinstance(data, JsonResponse):
        return data

    form = QuoteForm(data)
    if not form.is_valid():
        errors = {field: [error.code for error in items] for field, items in form.errors.as_data().items()}
        return JsonResponse({'errors': errors}, status=400)

    try:
        chef = Chef.objects.get(slug=form.cleaned_data['preferred_chef_slug'])
    except Chef.DoesNotExist:
        return JsonResponse({'errors': {'preferred_chef_slug': ['unknown_chef']}}, status=400)

    try:
        price = calculate_booking_price(chef, form.cleaned_data['add_on_slugs'], form.cleaned_data['guest_count'])
    except GuestCountPricingError:
        return JsonResponse({'errors': {'guest_count': ['max_value']}}, status=400)
    except ValueError:
        return JsonResponse({'errors': {'add_on_slugs': ['invalid_selection']}}, status=400)

    return JsonResponse({
        'currency': 'CAD',
        'chef_price_cad': format(price.chef_price_cad, '.2f'),
        'add_on_charges': serialize_add_on_charges(price),
        'subtotal_cad': format(price.subtotal_cad, '.2f'),
        'platform_fee_cad': format(price.platform_fee_cad, '.2f'),
        'tax_cad': format(price.tax_cad, '.2f'),
        'total_cad': format(price.total_cad, '.2f'),
    })
# VA

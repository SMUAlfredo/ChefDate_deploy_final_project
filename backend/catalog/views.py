from django.db.models import Prefetch
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from .add_ons import ADD_ONS
from .models import Chef, Cuisine, CuisinePhoto


@require_GET
def list_catalog(request):
    # Return the public cuisine catalog and its prefetched chef records.
    cuisines = Cuisine.objects.order_by('slug').prefetch_related(
        Prefetch('chef_set', queryset=Chef.objects.order_by('slug')),
    )
    catalog = [
        {
            'slug': cuisine.slug,
            'name': cuisine.name,
            'chefs': [
                {
                    'slug': chef.slug,
                    'name': chef.name,
                    'base_price_cad': format(chef.base_price_cad, '.2f'),
                    'rating': float(chef.rating),
                }
                for chef in cuisine.chef_set.all()
            ],
        }
        for cuisine in cuisines
    ]
    return JsonResponse(catalog, safe=False)


@require_GET
def list_add_ons(request):
    # Expose the available add-ons and their server-defined CAD unit prices.
    return JsonResponse(
        [
            {'slug': slug, 'name': service.name, 'price_cad': format(service.price_cad, '.2f')}
            for slug, service in ADD_ONS.items()
        ],
        safe=False,
    )


@require_GET
def cuisine_photo(request, slug):
    # Serve the catalog JPEG for the requested cuisine slug.
    jpeg = get_object_or_404(
        CuisinePhoto.objects.values_list('jpeg', flat=True),
        cuisine__slug=slug,
    )
    return HttpResponse(bytes(jpeg), content_type='image/jpeg')
# VA

from django.core.exceptions import ValidationError


def read_add_on_slugs(data):
    slugs = data.get('add_on_slugs', [])
    if not isinstance(slugs, list) or any(not isinstance(slug, str) for slug in slugs):
        raise ValidationError('Enter an array of add-on slugs.', code='invalid_type')
    return slugs

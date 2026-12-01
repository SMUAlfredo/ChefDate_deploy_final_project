from django import forms

from .add_on_validation import read_add_on_slugs
from .pricing import BASE_GUEST_COUNT


class QuoteForm(forms.Form):
    # Validates the chef, add-ons, and guest count used to calculate a price quote.
    preferred_chef_slug = forms.SlugField(max_length=50)
    add_on_slugs = forms.Field(required=False)
    guest_count = forms.IntegerField(required=False, min_value=1)

    def clean_preferred_chef_slug(self):
        # Require a JSON string for the validated chef identifier.
        if not isinstance(self.data['preferred_chef_slug'], str):
            raise forms.ValidationError('Enter a chef slug.', code='invalid_type')
        return self.cleaned_data['preferred_chef_slug']

    def clean_add_on_slugs(self):
        # Apply the same add-on input rules as booking creation.
        return read_add_on_slugs(self.data)

    def clean_guest_count(self):
        # Use the base guest count when omitted and require an integer when supplied.
        if 'guest_count' not in self.data:
            return BASE_GUEST_COUNT
        if type(self.data['guest_count']) is not int:
            raise forms.ValidationError('Enter a whole number of guests.', code='invalid_type')
        return self.cleaned_data['guest_count']
# VA

from django import forms

from .add_on_validation import read_add_on_slugs


class QuoteForm(forms.Form):
    preferred_chef_slug = forms.SlugField(max_length=50)
    add_on_slugs = forms.Field(required=False)

    def clean_preferred_chef_slug(self):
        if not isinstance(self.data['preferred_chef_slug'], str):
            raise forms.ValidationError('Enter a chef slug.', code='invalid_type')
        return self.cleaned_data['preferred_chef_slug']

    def clean_add_on_slugs(self):
        return read_add_on_slugs(self.data)

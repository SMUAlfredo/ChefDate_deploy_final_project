from django import forms


class QuoteForm(forms.Form):
    preferred_chef_slug = forms.SlugField(max_length=50)
    add_on_slugs = forms.Field(required=False)

    def clean_preferred_chef_slug(self):
        if not isinstance(self.data['preferred_chef_slug'], str):
            raise forms.ValidationError('Enter a chef slug.', code='invalid_type')
        return self.cleaned_data['preferred_chef_slug']

    def clean_add_on_slugs(self):
        slugs = self.data.get('add_on_slugs', [])
        if not isinstance(slugs, list) or any(not isinstance(slug, str) for slug in slugs):
            raise forms.ValidationError('Enter an array of add-on slugs.', code='invalid_type')
        return slugs

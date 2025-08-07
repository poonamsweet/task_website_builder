
from django import forms

class WebsiteForm(forms.Form):
    title = forms.CharField(max_length=255, widget=forms.TextInput(attrs={'class': 'form-control'}))
    business_type = forms.CharField(label='Business Type', widget=forms.TextInput(attrs={'class': 'form-control'}))
    industry = forms.CharField(label='Industry', widget=forms.TextInput(attrs={'class': 'form-control'}))



class WebsiteUpdateForm(forms.Form):
    title = forms.CharField(max_length=255, widget=forms.TextInput(attrs={'class': 'form-control'}))
    hero = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    about = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control'}))
    services = forms.CharField(help_text="Comma separated", widget=forms.TextInput(attrs={'class': 'form-control'}))
    image_url = forms.URLField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))

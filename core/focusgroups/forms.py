from django import forms
from .models import Persona

class StimulusForm(forms.Form):
    stimulus = forms.CharField(
        label='Headline',
        max_length=300,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Enter your headline for testing...'
        })
    )

class AdFocusGroupForm(forms.Form):
    stimulus = forms.CharField(
        label='Headline',
        max_length=300,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Enter your headline for testing...'
        })
    )
    persona = forms.ModelChoiceField(
        queryset=Persona.objects.filter(is_active=True),
        empty_label="Select a persona...",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

class BulkAdFocusGroupForm(forms.Form):
    headlines = forms.CharField(
        label='Headlines (one per line or separated by commas)',
        widget=forms.Textarea(attrs={
            'rows': 8,
            'placeholder': 'Enter multiple headlines:\n\nHeadline 1\nHeadline 2\nHeadline 3\n\nOr:\nHeadline 1, Headline 2, Headline 3'
        }),
        help_text='Enter multiple headlines separated by commas or new lines. Each headline will be tested with the selected persona.'
    )
    persona = forms.ModelChoiceField(
        queryset=Persona.objects.filter(is_active=True),
        empty_label="Select a persona...",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

class EnhancedStimulusForm(forms.Form):
    ENVIRONMENT_CHOICES = [
        ('landing_page_headline', 'Landing Page Headline'),
        ('email_subject', 'Email Subject Line'),
        ('social_media_post', 'Social Media Post'),
        ('product_description', 'Product Description'),
        ('blog_title', 'Blog Post Title'),
        ('ad_copy', 'Advertisement Copy'),
        ('value_proposition', 'Value Proposition'),
        ('call_to_action', 'Call to Action'),
        ('product_name', 'Product Name'),
        ('tagline', 'Tagline/Slogan'),
        ('custom', 'Custom Environment')
    ]
    
    environment = forms.ChoiceField(
        choices=ENVIRONMENT_CHOICES,
        label='What are you testing?',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    custom_environment = forms.CharField(
        label='Custom Environment',
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Describe the context (e.g., "This is a headline for a SaaS landing page")',
            'style': 'display: none;'
        }),
        help_text='Only fill this if you selected "Custom Environment" above'
    )
    
    stimulus = forms.CharField(
        label='Content to Test',
        max_length=500,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Enter your content for testing...'
        })
    )
    
    persona = forms.ModelChoiceField(
        queryset=Persona.objects.filter(is_active=True),
        empty_label="Select a persona...",
        label='Who should evaluate this?',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

from django import forms
from .models import UserProfile


class UserProfileForm(forms.ModelForm):
    """Profile edit form with comma-separated input for list fields."""
    interests_text = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., AI, Web Development, Data Science'
        }),
        label='Interests (comma-separated)',
        help_text='Enter your interests separated by commas.'
    )
    skills_text = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., Python, SQL, JavaScript'
        }),
        label='Skills (comma-separated)',
        help_text='Enter your current skills separated by commas.'
    )

    class Meta:
        model = UserProfile
        fields = ['qualification', 'stream', 'career_goals']
        widgets = {
            'qualification': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g., B.Sc Computer Science'
            }),
            'stream': forms.Select(attrs={'class': 'form-select'}, choices=[
                ('', '-- Select Stream --'),
                ('Science', 'Science'),
                ('Commerce', 'Commerce'),
                ('Arts', 'Arts'),
                ('Engineering', 'Engineering'),
                ('Management', 'Management'),
                ('Medical', 'Medical'),
                ('Other', 'Other'),
            ]),
            'career_goals': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Describe your career aspirations...'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['interests_text'].initial = ', '.join(self.instance.interests or [])
            self.fields['skills_text'].initial = ', '.join(self.instance.skills or [])

    def save(self, commit=True):
        profile = super().save(commit=False)
        interests_raw = self.cleaned_data.get('interests_text', '')
        skills_raw = self.cleaned_data.get('skills_text', '')
        profile.interests = [i.strip() for i in interests_raw.split(',') if i.strip()]
        profile.skills = [s.strip() for s in skills_raw.split(',') if s.strip()]
        if commit:
            profile.save()
        return profile

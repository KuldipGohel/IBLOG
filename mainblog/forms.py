from django import forms
from django.contrib.auth.forms import UserCreationForm
from tinymce.widgets import TinyMCE
from .models import Post, CustomUser, Contact
import uuid
import re

# Post Creation Form
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'cat', 'suggested_category', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter post title'}),
            'content': TinyMCE(attrs={'cols': 80, 'rows': 20, 'placeholder': 'Write your content here...'}),
            'cat': forms.Select(attrs={'class': 'form-select'}),
            'suggested_category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Suggest a category...'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }


# Email-based Signup Form
class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['email', 'password1', 'password2']

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match")

        # Strong password validation
        pattern = r'^(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$'
        if not re.match(pattern, password1):
            raise forms.ValidationError(
                "Password must be at least 8 characters long and include an uppercase letter, number, and special character."
            )

        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        email = self.cleaned_data.get('email')

        # Generate clean username from email
        base_username = email.split('@')[0]
        clean_username = re.sub(r'[^a-zA-Z]', '', base_username).lower()

        username = clean_username
        suffix_char = ord('a')

        while CustomUser.objects.filter(username=username).exists():
            username = f"{clean_username}{chr(suffix_char)}"
            suffix_char += 1
            if suffix_char > ord('z'):
                username = f"{clean_username}{uuid.uuid4().hex[:3]}"
                break

        user.username = username
        user.email = email

        if commit:
            user.save()
        return user
    


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

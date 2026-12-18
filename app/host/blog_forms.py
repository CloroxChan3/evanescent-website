from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ("title", "summary", "category", "body")
        widgets = {
            "body": forms.Textarea(attrs={"rows": 17, "placeholder": "Write your post..."}),
            "summary": forms.Textarea(attrs={"rows": 3}),
        }
        labels = {"summary": "Short description", "body": "Article"}

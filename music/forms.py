from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Genre, ReleaseReview

PRIORITY_CHOICES = [
    ("popular", "Самые популярные"),
    ("engaged", "С высокой вовлечённостью"),
    ("rising", "Набирающие популярность"),
]


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Пользователь с таким email уже существует.")
        return email


class DiscoveryForm(forms.Form):
    genre = forms.ModelChoiceField(
        queryset=Genre.objects.all(),
        label="Жанр",
        empty_label=None,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    priority = forms.ChoiceField(
        choices=PRIORITY_CHOICES,
        label="Что важнее",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    limit = forms.IntegerField(
        label="Сколько исполнителей показать",
        min_value=1,
        max_value=10,
        initial=5,
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )


class ReleaseReviewForm(forms.ModelForm):
    class Meta:
        model = ReleaseReview
        fields = ("rating", "comment")
        widgets = {
            "rating": forms.Select(
                choices=[(i, f"{i} / 5") for i in range(1, 6)],
                attrs={"class": "form-select"},
            ),
            "comment": forms.Textarea(
                attrs={"class": "form-control", "rows": 3, "placeholder": "Ваше мнение о релизе"}
            ),
        }

    def clean_comment(self):
        comment = self.cleaned_data["comment"].strip()
        if len(comment) < 10:
            raise forms.ValidationError("Отзыв должен содержать не менее 10 символов.")
        return comment

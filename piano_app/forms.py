from . import views
from django.conf import settings
from django.contrib.staticfiles.urls import static

from django import forms
from .models import Piano

class PianoForm(forms.ModelForm):
    class Meta:
        model = Piano
        fields = '__all__'
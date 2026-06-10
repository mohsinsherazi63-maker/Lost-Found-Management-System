from django import forms
from django.contrib.auth.models import User
from .models import LostItem, FoundItem
from .models import FoundItem
from .models import ClaimRequest


class RegisterForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    class Meta:
        model = User

        fields = [
            'username',
            'email',
            'password'
        ]
        
class LostItemForm(forms.ModelForm):
    class Meta:
        model = LostItem
        fields = [
            'category',
            'title',
            'description',
            'location',
            'date_lost',
            'image'
        ]
        


class FoundItemForm(forms.ModelForm):

    class Meta:
        model = FoundItem

        fields = [
            'category',
            'title',
            'description',
            'location',
            'date_found',
            'image'
        ]
        
class ClaimRequestForm(forms.ModelForm):

    class Meta:
        model = ClaimRequest
        fields = ['message']
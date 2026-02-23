from django import forms

from .models import (
    Transaction,
)


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        exclude = ["user", "date_created", "last_updated"]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input input-primary'}),
            'description': forms.Textarea(attrs={'class': 'textarea h-24'}),
            'amount': forms.NumberInput(attrs={'class': 'input input-secondary'}),
            'paid_on': forms.DateInput(attrs={'type': 'date', 'class': 'input'}),
            'is_paid': forms.CheckboxInput(attrs={'class': 'checkbox'}),
            'category': forms.Select(attrs={'class': 'select select-bordered'}),
            'recurrence': forms.Select(attrs={'class': 'select select-bordered'}),
            'merchant': forms.Select(attrs={'class': 'select select-bordered'}),
            'notes': forms.Textarea(attrs={'class': 'textarea h-24'}),
            'account': forms.Select(attrs={'class': 'select select-bordered'}),
        }

import sys

from django import forms

from .models import (
    Transaction, Account, RecurringTransaction, Merchant, Category
)


class TransactionForm(forms.ModelForm):
    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(user=self.user)
        self.fields['recurrence'].queryset = RecurringTransaction.objects.filter(user=self.user)
        self.fields['merchant'].queryset = Merchant.objects.filter(user=self.user)
        self.fields['account'].queryset = Account.objects.filter(user=self.user)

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


class TransferForm(TransactionForm):
    receiver_account = forms.ModelChoiceField(
        queryset=Account.objects.none(),
        widget=forms.Select(attrs={"class": "select select-bordered"})
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, user=user, **kwargs)

        if user is not None:
            self.fields['receiver_account'].queryset = Account.objects.filter(user=user)

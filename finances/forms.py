from django import forms

from .models import (
    Transaction, Account, RecurringTransaction, Merchant, Category, Currency, AccountGroup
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
            'amount': forms.NumberInput(attrs={'class': 'input input-primary'}),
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


class CurrencyForm(forms.ModelForm):
    class Meta:
        model = Currency
        exclude = []
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input input-primary'}),
            'currency_code': forms.TextInput(attrs={'class': 'input input-primary'}),
            'currency_symbol': forms.TextInput(attrs={'class': 'input input-primary'}),
        }


class MerchantForm(forms.ModelForm):
    class Meta:
        model = Merchant
        exclude = ["user"]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input input-primary'}),
            'description': forms.Textarea(attrs={'class': 'textarea h-24'}),
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        exclude = ["user"]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input input-primary'}),
            'description': forms.Textarea(attrs={'class': 'textarea h-24'}),
            'type': forms.Select(attrs={'class': 'select select-bordered'}),
        }


class RecurringTransactionForm(forms.ModelForm):
    class Meta:
        model = RecurringTransaction
        exclude = ["user"]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input input-primary'}),
            'description': forms.Textarea(attrs={'class': 'textarea h-24'}),
            'frequency': forms.Select(attrs={'class': 'select select-bordered'}),
            'due_date': forms.DateInput(attrs={'type': 'date', 'class': 'input'}),
        }


class AccountForm(forms.ModelForm):
    class Meta:
        model = Account
        exclude = ["user", "created"]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input input-primary'}),
            'group': forms.Select(attrs={'class': 'select select-bordered'}),
            'balance': forms.NumberInput(attrs={'class': 'input input-primary'}),
            'currency': forms.Select(attrs={'class': 'select select-bordered'}),
            'provider': forms.TextInput(attrs={'class': 'input input-primary'}),
        }


class AccountGroupForm(forms.ModelForm):
    class Meta:
        model = AccountGroup
        exclude = []
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input input-primary'}),
            'description': forms.Textarea(attrs={'class': 'textarea h-24'}),
        }

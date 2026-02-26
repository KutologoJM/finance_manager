from typing import TYPE_CHECKING
from django.http import HttpResponseNotAllowed, HttpResponse
from django.shortcuts import render
from django.views.generic import TemplateView
from finances import forms

from finances.services.transactions import TransactionProcessor, TransactionStatuses

if TYPE_CHECKING:
    from finances.models import Transaction


# Create your views here.

class Dashboard(TemplateView):
    template_name = "pages/Dashboard.html"
    extra_context = {'transaction_type': 'payment'}


class TestingGround(TemplateView):
    template_name = "testing_ground.html"


# noinspection PyDictCreation
def create_transaction(request, transaction_type):
    context = {}
    context["transaction_type"] = transaction_type
    # ----------------------------------------------------------------------#
    if request.method == "GET":
        if transaction_type == "payment":
            form = forms.TransactionForm(user=request.user)
        elif transaction_type == "transfer":
            form = forms.TransferForm(user=request.user)
        else:
            return HttpResponse("Unsupported transaction type")
        context['form'] = form
        return render(request, "components/transaction_form_as_a_card.html", context=context)


    elif request.method == "POST":
        if transaction_type == "payment":
            form = forms.TransactionForm(request.POST, user=request.user)
        elif transaction_type == "transfer":
            form = forms.TransferForm(request.POST, user=request.user)
        else:
            return HttpResponse("Unsupported transaction type")
        if form.is_valid():
            if transaction_type == 'transfer':
                receiver_account = form.cleaned_data['receiver_account']
            else:
                receiver_account = None

            transaction: Transaction = form.save(commit=False)
            transaction.user = request.user

            processor = TransactionProcessor(transaction, receiver_account)
            status = processor.main()

            if status == TransactionStatuses.SUCCESS:
                return render(request, "components/transaction_creation_success.html", context=context)

            elif status == TransactionStatuses.UNSUPPORTED:
                return render(request, "components/transaction_creation_failed.html", context=context)
            else:
                return HttpResponse("Unrecognized status for transaction")
        else:
            context['form'] = form
            return render(request, "components/transaction_form_as_a_card.html", context=context)
    else:
        return HttpResponseNotAllowed("Unsupported method")


def universal_create_view(request, form_slug):
    form_mapping = {
        "currency-form": forms.CurrencyForm,
        "merchant-form": forms.MerchantForm,
        "category-form": forms.CategoryForm,
        "recurring-transaction-form": forms.RecurringTransactionForm,
        "account-form": forms.AccountForm,
        "account-group-form": forms.AccountGroupForm,

    }
    context = {}
    if form_slug == "recurring-transaction-form":  # todo add logic to handle multi word names
        form_name = "Recurring Transaction"
    elif form_slug == "account-group-form":
        form_name = "Account Group"
    else:
        form_name = str(form_slug).split('-')[0]
    context['form_name'] = form_name.capitalize()

    if request.method == "GET":
        context["form_slug"] = form_slug
        context["form"] = form_mapping[form_slug]
        return render(request, 'components/universal_form_as_a_card.html', context=context)

    elif request.method == "POST":
        match form_slug:
            case "currency-form":
                form = forms.CurrencyForm(request.POST)
                needs_user = False
            case "merchant-form":
                form = forms.MerchantForm(request.POST)
                needs_user = True
            case "category-form":
                form = forms.CategoryForm(request.POST)
                needs_user = True
            case "recurring-transaction-form":
                form = forms.RecurringTransactionForm(request.POST)
                needs_user = True
            case "account-form":
                form = forms.AccountForm(request.POST)
                needs_user = True
            case "account-group-form":
                form = forms.AccountGroupForm(request.POST)
                needs_user = False
            case _:
                return HttpResponse("Unrecognized form")  # fixme change to a proper error

        if form.is_valid():
            form_instance = form.save(commit=False)
            if needs_user:
                form_instance.user = request.user
            form_instance.save()
            return render(request, "components/form_creation_success.html", context=context)

        else: # if form is not valid
            context["form_slug"] = form_slug
            context["form"] = form
            context['status'] = 400
            return render(request, "components/universal_form_as_a_card.html", context=context)

    else:
        return HttpResponseNotAllowed("Unsupported method")

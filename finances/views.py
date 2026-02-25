from typing import TYPE_CHECKING
from django.http import HttpResponseNotAllowed, HttpResponse
from django.shortcuts import render
from django.views.generic import TemplateView
from .forms import TransactionForm, TransferForm

from finances.services.transactions import TransactionProcessor, TransactionStatuses

if TYPE_CHECKING:
    from finances.models import Transaction


# Create your views here.

class Dashboard(TemplateView):
    template_name = "pages/Dashboard.html"
    extra_context = {'transaction_type': 'payment'}


"""def create_transaction_deprecated(request):
    context = {}
    if request.method == "POST":
        user = request.user
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            recurrence = transaction.recurrence

            if recurrence:
                if is_valid_transaction():
                    pass
                else:
                    pass
                # run reminder logic
                recurrence: RecurringTransaction
                print(recurrence.reminder)
                recurrence.reminder.transaction = transaction
                recurrence.reminder.transaction_completed = True

                print(recurrence.reminder)
            transaction.save()
            recurrence.reminder.save()
            context['success'] = True
            context['recurrence'] = recurrence
        else:
            context['success'] = False
        return render(request, "transaction_test.html", context=context)
    else:
        return HttpResponseNotAllowed(["INVALID METHOD"])"""


def create_transaction_(request):
    context = {}
    if request.method == "POST":
        form = TransactionForm(request.POST, user=request.user)
        if form.is_valid():
            print(form.cleaned_data)
            if form.cleaned_data['receiver_account']:
                receiver_account = form.cleaned_data['receiver_account']
            else:
                receiver_account = None
            transaction: Transaction = form.save(commit=False)
            transaction.user = request.user
            processor = TransactionProcessor(transaction, receiver_account)
            status = processor.main()
            print(status)
            if status == "Success":
                print("Success")
                return render(request, "partials/transaction_success.html", context=context)
            else:
                print("Failed")
                context['status'] = "Creation Failed"
                context['form'] = form
                return render(request, "partials/transaction_error.html", context=context)
        else:
            print("Unknown error")
            return HttpResponse("Unknown error")


    elif request.method == "GET":
        transaction_type = request.GET.get("transaction_type")
        if transaction_type == "payment":
            form = TransactionForm(user=request.user)
        elif transaction_type == "transfer":
            form = TransferForm(user=request.user)
        elif transaction_type is None or transaction_type == "":
            return HttpResponse("Missing transaction type")
        else:
            return HttpResponse("Unsupported transaction type")
        context['form'] = form
        return render(request, "partials/transaction_form.html", context=context)
    else:
        return HttpResponseNotAllowed(["INVALID METHOD"])


def successful_transaction(request):
    return render(request, "partials/transaction_success.html")


# noinspection PyDictCreation
def create_transaction(request, transaction_type):
    context = {}
    context["transaction_type"] = transaction_type
    # ----------------------------------------------------------------------#
    if request.method == "GET":
        if transaction_type == "payment":
            form = TransactionForm(user=request.user)
        elif transaction_type == "transfer":
            form = TransferForm(user=request.user)
        else:
            return HttpResponse("Unsupported transaction type")
        context['form'] = form
        return render(request, "partials/transaction_form.html", context=context)


    elif request.method == "POST":
        if transaction_type == "payment":
            form = TransactionForm(request.POST, user=request.user)
        elif transaction_type == "transfer":
            form = TransferForm(request.POST, user=request.user)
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
                return render(request, "partials/transaction_success.html", context=context)

            elif status == TransactionStatuses.UNSUPPORTED:
                context['form'] = form
                return render(request, "partials/transaction_error.html", context=context)
            else:
                return HttpResponse("Unrecognized status for transaction")
        else:
            context['form'] = form
            return render(request, "partials/transaction_form.html", context=context)
    else:
        return HttpResponseNotAllowed("Unsupported method")

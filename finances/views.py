from typing import TYPE_CHECKING
from django.http import HttpResponseNotAllowed
from django.shortcuts import render
from django.views.generic import TemplateView
from .forms import TransactionForm

if TYPE_CHECKING:
    from .models import RecurringTransaction
# from .services.transactions import is_valid_transaction


# Create your views here.

class Dashboard(TemplateView):
    template_name = "pages/Dashboard.html"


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


def create_transaction(request):
    context = {}
    if request.method == "POST":
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            if False: #transaction.recurrence
                recurring_transaction: RecurringTransaction = transaction.recurrence
                if transaction.is_paid: # todo validation on the form to ask the user if they are intentionally adding a payment for the month if one has already been made
                    # check for reminders is if transaction.month == reminder.month then transaction for recc already exists
                    recurring_transaction.reminder.transaction = transaction # todo logic to ensure that all recurring transactions have a reminder, will run daily before reminder queuing
                    recurring_transaction.reminder.transaction_completed = True
                elif transaction.is_paid: # todo one branch is for the first transaction of that billing cycle, another for repeat payments and another for unpaid
                    pass
                else:
                    transaction.recurrence = None
                    context['Errors'] = "Unpaid transaction cannot be added to recurrence" # todo allow unpaid transactions that can be updated, check for adding to recurrence can be recalled on that logic
            transaction.save()
            return render(request, "partials/transaction_success.html", context=context)
        else:
            context['status'] = "Creation Failed"
            context['form'] = form
            return render(request, "partials/transaction_error.html", context=context)

    elif request.method == "GET":
        form = TransactionForm()
        context['form'] = form
        return render(request, "partials/transaction_form.html", context=context)
    else:
        return HttpResponseNotAllowed(["INVALID METHOD"])


def successful_transaction(request):
    return render(request, "partials/transaction_success.html")

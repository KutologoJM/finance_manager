from datetime import date

from finances.business_logic import init_django_environment, calculate_date_with_timedelta, notify_admins_on_event

init_django_environment()

from finances.models import RecurringTransactionReminder, RecurringTransaction


# Each Recurring Transaction must have a reminder scheduled, if no reminder exists then create one using (date)

def reminder_logic(rec_transaction: RecurringTransaction):
    due_date: date = rec_transaction.due_date
    frequency: str = rec_transaction.frequency
    reminder_date = None
    today = date.today()
    try:
        reminder: RecurringTransactionReminder | None = rec_transaction.reminder
    except RecurringTransactionReminder.DoesNotExist:
        reminder = None

    if reminder is not None:  # end result is to delete the reminder and set a new one

        transaction_completed: bool = reminder.transaction_completed

        if due_date >= today:
            return "Reminder still valid"

        if reminder.transaction is None:
            reminder.transaction_completed = False
            reminder.save()
            return "Must have a valid transaction in order to delete reminder"

        if transaction_completed:
            reminder.delete()  # delete and continue with creation of new reminder
        else:
            # logic to send a new reminder if checks fail
            # logic to determine if the transaction present is valid and thus the reminder can be deleted
            event_details = {
                "type": "Warning",
                "info": "Transaction present but not marked as completed, inspection needed."
            }
            notify_admins_on_event(event_details)

            return "Reminder state needs to be updated"  # return early and prevent creation

    # logic to create a new reminder
    if due_date < today:  # Only update if due date is already in the past
        while due_date < today:
            due_date = calculate_date_with_timedelta(frequency=frequency, old_date=due_date)
            print("Incrementing due date")
            print(due_date)
        rec_transaction.due_date = due_date
        rec_transaction.save()
        reminder_date = due_date
    elif due_date > today:  # new reminder will be set to current due date
        reminder_date = due_date


    RecurringTransactionReminder.objects.create(
        recurring_transaction=rec_transaction,
        date_of_reminder=reminder_date,
    )
    return "Created"


test_recurring_transaction = RecurringTransaction.objects.get(pk=2)
print(reminder_logic(test_recurring_transaction))


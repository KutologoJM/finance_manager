from datetime import date
from django.utils.timezone import localdate
from enum import Enum, auto

from finances.models import RecurringTransactionReminder, RecurringTransaction, Transaction
from finances.utils import calculate_new_date_using_timedelta
from finances.utils.dates import time_deltas


class ReminderStatus(Enum):
    UNFULFILLED_TRANSACTION = auto()
    COMPLETED_EARLY = auto()
    EXPIRED = auto()
    VALID = auto()
    INVALID = auto()
    DOES_NOT_EXIST = auto()


class ProcessorStatus(Enum):
    RUNNING = auto()
    COMPLETED = auto()


"""
Reminder creation is done daily using celery tasks.
Updates, deletions and execution is handled daily as well by celery 
"""

reminder_queue = []


def create_reminder(recurring_transaction: RecurringTransaction, date_of_reminder: date,
                    transaction: Transaction = None,
                    transaction_completed: bool = False) -> RecurringTransactionReminder:
    reminder = RecurringTransactionReminder.objects.create(
        recurring_transaction=recurring_transaction,  # required
        date_of_reminder=date_of_reminder,  # required
        transaction=transaction,  # optional
        transaction_completed=transaction_completed  # default False
    )
    return reminder


def delete_reminder(reminder: RecurringTransactionReminder):
    reminder.delete()


def fetch_reminder_status(reminder: RecurringTransactionReminder):
    if reminder is None:
        return ReminderStatus.DOES_NOT_EXIST

    reminder_validation = validate_reminder(reminder)

    if reminder_validation is None:
        raise ValueError("Unable to determine reminder status")
    else:
        return reminder_validation


def reminder_is_within_1_billing_cycle(reminder: RecurringTransactionReminder):
    due_date = reminder.recurring_transaction.due_date
    date_of_reminder = reminder.date_of_reminder
    frequency = reminder.recurring_transaction.frequency
    time_delta = time_deltas[frequency]
    next_due_date = due_date + time_delta
    return date_of_reminder in {due_date, next_due_date}


def validate_reminder(reminder: RecurringTransactionReminder):
    due_date = reminder.recurring_transaction.due_date
    today = localdate()
    transaction_completed = reminder.transaction_completed

    if reminder_is_within_1_billing_cycle(reminder):
        if due_date >= today and transaction_completed:
            return ReminderStatus.COMPLETED_EARLY

        elif due_date >= today and not transaction_completed:
            return ReminderStatus.VALID

        elif due_date < today and not transaction_completed:
            return ReminderStatus.UNFULFILLED_TRANSACTION

        elif due_date < today and transaction_completed:
            return ReminderStatus.EXPIRED
        else:
            raise ValueError("Cannot complete validation")
    else:
        return ReminderStatus.INVALID


def compose_new_reminder(recurring_transaction: RecurringTransaction, previous_transaction_was_completed: bool = False):
    due_date = recurring_transaction.due_date
    updated_due_date = None
    today = localdate()
    frequency = recurring_transaction.frequency
    if due_date < today:
        while due_date < today:
            updated_due_date = calculate_new_date_using_timedelta(frequency=frequency,
                                                                  old_date=due_date)
            due_date = updated_due_date
        recurring_transaction.due_date = updated_due_date
        recurring_transaction.save()
    elif due_date > today and previous_transaction_was_completed:
        updated_due_date = calculate_new_date_using_timedelta(frequency=frequency,
                                                              old_date=due_date)
        recurring_transaction.due_date = updated_due_date
        recurring_transaction.save()

    date_of_reminder = recurring_transaction.due_date

    new_reminder = create_reminder(date_of_reminder=date_of_reminder, recurring_transaction=recurring_transaction)
    if new_reminder:
        return new_reminder
    else:
        return None


class ReminderProcessor:
    """
    Scans recurring transactions and creates, deletes or updates reminders accordingly.
    """

    def __init__(self, recurring_transaction: RecurringTransaction):
        self.recurring_transaction = recurring_transaction
        try:
            self.reminder: RecurringTransactionReminder | None = recurring_transaction.reminder
        except RecurringTransactionReminder.DoesNotExist:
            self.reminder = None
        self.processor_status = ProcessorStatus.RUNNING
        self.today = localdate()

    def main(self):
        print("ReminderProcessor started")
        try:
            self.reminder = self.recurring_transaction.reminder
        except RecurringTransactionReminder.DoesNotExist:
            self.reminder = None

        status = fetch_reminder_status(self.reminder)

        if status == ReminderStatus.DOES_NOT_EXIST:
            print("Reminder does not exist")
            compose_new_reminder(self.recurring_transaction)

        elif status in {ReminderStatus.INVALID, ReminderStatus.EXPIRED}:
            print(f"Reminder {status}")
            delete_reminder(self.reminder)
            compose_new_reminder(self.recurring_transaction)

        elif status == ReminderStatus.COMPLETED_EARLY:
            print("Reminder completed early")
            delete_reminder(self.reminder)
            compose_new_reminder(
                self.recurring_transaction,
                previous_transaction_was_completed=True
            )

        elif status == ReminderStatus.UNFULFILLED_TRANSACTION:
            print("Transaction unfulfilled")
            # email user
            pass
        elif status == ReminderStatus.VALID:
            print("Reminder valid")
        else:
            print("Reminder status not recognized")

        # VALID
        print("Exiting processor")

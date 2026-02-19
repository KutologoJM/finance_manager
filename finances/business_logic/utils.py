from datetime import timedelta, date
from dateutil.relativedelta import relativedelta
from django.core.mail import mail_admins


def init_django_environment():
    import os
    import django
    from dotenv import load_dotenv

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Finance_Manager.settings.dev")
    django.setup()
    load_dotenv()


def day_with_suffix(date_obj):
    day = date_obj.day
    if 11 <= day <= 13:
        suffix = 'th'
    else:
        last_digit = day % 10
        if last_digit == 1:
            suffix = 'st'
        elif last_digit == 2:
            suffix = 'nd'
        elif last_digit == 3:
            suffix = 'rd'
        else:
            suffix = 'th'
    return f"{day}{suffix}"


def calculate_date_with_timedelta(frequency, old_date):
    from finances.models import TransactionFrequency
    new_date = None
    frequency: TransactionFrequency
    old_date: date
    match frequency:
        case TransactionFrequency.DAILY:
            new_date = old_date + timedelta(days=1)
        case TransactionFrequency.WEEKLY:
            new_date = old_date + timedelta(days=7)
        case TransactionFrequency.BI_WEEKLY:
            new_date = old_date + timedelta(days=14)
        case TransactionFrequency.MONTHLY:
            new_date = old_date + relativedelta(months=1)
        case TransactionFrequency.BI_MONTHLY:
            new_date = old_date + relativedelta(months=2)
        case TransactionFrequency.QUARTERLY:
            new_date = old_date + relativedelta(months=3)
        case TransactionFrequency.BI_ANNUALLY:
            new_date = old_date + relativedelta(months=6)
        case TransactionFrequency.ANNUALLY:
            new_date = old_date + relativedelta(years=1)

    return new_date


def notify_admins_on_event(event_details: dict):
    subject = f"Event Alert: {event_details['type']}"
    message = f"Details:\n{event_details['info']}"
    mail_admins(subject, message, fail_silently=False)

from dateutil.relativedelta import relativedelta
from datetime import timedelta, date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from finances.models import  TransactionFrequency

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


time_deltas = {
    "daily": timedelta(days=1),
    "weekly": timedelta(days=7),
    "bi_weekly": timedelta(days=14),
    "monthly": relativedelta(months=1),
    "bi_monthly": relativedelta(months=2),
    "quarterly": relativedelta(months=3),
    "bi_annually": relativedelta(months=6),
    "annually": relativedelta(years=1)
}


def calculate_new_date_using_timedelta(frequency: TransactionFrequency, old_date: date):
    time_delta: timedelta | relativedelta = time_deltas[frequency]
    new_date = old_date + time_delta
    return new_date



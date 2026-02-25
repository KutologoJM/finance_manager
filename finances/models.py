import datetime

from django.db import models
from django.conf import settings
from django_extensions.db.fields import CreationDateTimeField, ModificationDateTimeField

from finances.utils.dates import day_with_suffix


# Create your models here.

class TransactionType(models.TextChoices):
    EXPENSE = "expense", "Expense"
    INCOME = "income", "Income"
    TRANSFER = "transfer", "Transfer"


class TransactionFrequency(models.TextChoices):
    DAILY = "daily", "Daily"
    WEEKLY = "weekly", "Weekly"
    MONTHLY = "monthly", "Monthly"
    QUARTERLY = "quarterly", "Quarterly"
    ANNUALLY = "annually", "Annually"

    BI_WEEKLY = "bi_weekly", "Bi-Weekly"
    BI_MONTHLY = "bi_monthly", "Bi-Monthly"
    BI_ANNUALLY = "bi_annually", "Bi-Annually"

    NO_REPEAT = "no_repeat", "No Repeat"


class CategoryType(models.TextChoices):
    EXPENSE = "expense", "Expense"
    INCOME = "income", "Income"
    TRANSFER = "transfer", "Transfer"


class Days(models.IntegerChoices):
    FIRST = 1, "First Day"
    SECOND = 2, "Second Day"
    THIRD = 3, "Third Day"
    FOURTH = 4, "Fourth Day"
    FIFTH = 5, "Fifth Day"
    SIXTH = 6, "Sixth Day"
    SEVENTH = 7, "Seventh Day"
    EIGHTH = 8, "Eighth Day"
    NINTH = 9, "Ninth Day"
    TENTH = 10, "Tenth Day"
    ELEVENTH = 11, "Eleventh Day"
    TWELFTH = 12, "Twelfth Day"
    THIRTEENTH = 13, "Thirteenth Day"
    FOURTEENTH = 14, "Fourteenth Day"
    FIFTEENTH = 15, "Fifteenth Day"
    SIXTEENTH = 16, "Sixteenth Day"
    SEVENTEENTH = 17, "Seventeenth Day"
    EIGHTEENTH = 18, "Eighteenth Day"
    NINETEENTH = 19, "Nineteenth Day"
    TWENTIETH = 20, "Twentieth Day"
    TWENTY_FIRST = 21, "Twenty-First Day"
    TWENTY_SECOND = 22, "Twenty-Second Day"
    TWENTY_THIRD = 23, "Twenty-Third Day"
    TWENTY_FOURTH = 24, "Twenty-Fourth Day"
    TWENTY_FIFTH = 25, "Twenty-Fifth Day"
    TWENTY_SIXTH = 26, "Twenty-Sixth Day"
    TWENTY_SEVENTH = 27, "Twenty-Seventh Day"
    TWENTY_EIGHTH = 28, "Twenty-Eighth Day"
    TWENTY_NINTH = 29, "Twenty-Ninth Day"
    THIRTIETH = 30, "Thirtieth Day"
    THIRTY_FIRST = 31, "Thirty-First Day"


class Transaction(models.Model):
    # user
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    # name and desc
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    amount = models.IntegerField()  # currency field
    # currency = models.ForeignKey("Currency", on_delete=models.PROTECT)
    # dates
    date_created = CreationDateTimeField()
    last_updated = ModificationDateTimeField()
    paid_on = models.DateField(null=True, blank=True)
    is_paid = models.BooleanField(default=False)
    # categorization
    category = models.ForeignKey("Category", on_delete=models.SET_NULL, null=True, blank=False)
    recurrence = models.ForeignKey("RecurringTransaction", on_delete=models.SET_NULL, null=True, blank=True)
    # type = models.CharField(choices=TransactionType, max_length=50, default=TransactionType.EXPENSE)
    merchant = models.ForeignKey("Merchant", on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)
    # tags = models.ManyToManyField("Tag", related_name="transactions")
    account = models.ForeignKey("Account", on_delete=models.CASCADE,
                                related_name="transactions")

    def __str__(self):
        return f"{self.account.currency.currency_symbol}{self.amount} {self.name} for {self.date_created}"

    class Meta:
        verbose_name_plural = "Transactions"
        verbose_name = "Transaction"


class Currency(models.Model):
    name = models.CharField(max_length=50)
    currency_code = models.CharField(max_length=5, unique=True)  # ISO 4217 code
    currency_symbol = models.CharField(max_length=5, blank=True)

    def __str__(self):
        return f"({self.currency_code}) {self.currency_symbol} {self.name}"

    class Meta:
        verbose_name_plural = "Currencies"
        verbose_name = "Currency"


class Merchant(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name}"

    class Meta:
        verbose_name_plural = "Merchants"
        verbose_name = "Merchant"


class Category(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    type = models.CharField(choices=CategoryType, max_length=50)

    def __str__(self):
        return f"{self.name} ({self.type})"

    class Meta:
        verbose_name_plural = "Categories"
        verbose_name = "Category"


class RecurringTransaction(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    # frequency of occurrence
    frequency = models.CharField(choices=TransactionFrequency, max_length=50, default=TransactionFrequency.NO_REPEAT)
    """due_day = models.PositiveSmallIntegerField(
        choices=Days, default=Days.FIRST
    )"""
    due_date = models.DateField(default=datetime.date(2026, 1, 1))  # YYYY, M, D needs to be set to the next due date

    def __str__(self):
        formatted_day = day_with_suffix(self.due_date)
        formatted_month = self.due_date.strftime("%B")
        return f"{self.frequency} {self.name} due on {formatted_month} {formatted_day}"

    class Meta:
        verbose_name_plural = "Recurring Transactions"
        verbose_name = "Recurring Transaction"


# https://app.moneytracker.cc/

class Account(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    group = models.ForeignKey("AccountGroup", on_delete=models.SET_NULL, null=True, blank=True)
    balance = models.IntegerField()
    currency = models.ForeignKey("Currency", on_delete=models.SET_NULL, null=True, blank=True)
    created = CreationDateTimeField()
    provider = models.CharField(max_length=100, blank=True)

    def __str__(self):
        if self.provider:
            return f"{self.provider} {self.name} Account ({self.currency.currency_code})"
        return f"{self.name} Account"

    class Meta:
        verbose_name_plural = "Accounts"
        verbose_name = "Account"


class AccountGroup(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name}"

    class Meta:
        verbose_name_plural = "Account Groups"
        verbose_name = "Account Group"


class RecurringTransactionReminder(models.Model):
    recurring_transaction = models.OneToOneField("RecurringTransaction", on_delete=models.CASCADE,
                                                 related_name="reminder")
    date_of_reminder = models.DateField()
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE, related_name="reminder",
                                       null=True, blank=True)
    transaction_completed = models.BooleanField(default=False)

    @property
    def display_name(self):
        formatted_day = day_with_suffix(self.date_of_reminder)
        formatted_month = self.date_of_reminder.strftime("%B")
        return f"{self.recurring_transaction.frequency} Reminder for {self.recurring_transaction.name} Date: {formatted_month} {formatted_day}"

    def __str__(self):
        return self.display_name

    class Meta:
        verbose_name = "Reminder"
        verbose_name_plural = " Reminders"

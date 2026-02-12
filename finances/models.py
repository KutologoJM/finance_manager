from django.db import models
from django.conf import settings
from django_extensions.db.fields import CreationDateTimeField, ModificationDateTimeField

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


class Transaction(models.Model):
    # user
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    # name and desc
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    amount = models.IntegerField()  # currency field
    currency = models.ForeignKey("Currency", on_delete=models.PROTECT)
    # dates
    date_of_transaction = CreationDateTimeField()
    last_updated = ModificationDateTimeField()
    # categorization
    category = models.ForeignKey("Category", on_delete=models.SET_NULL, null=True, blank=True)
    frequency = models.CharField(choices=TransactionFrequency, max_length=50, default=TransactionFrequency.NO_REPEAT)
    type = models.CharField(choices=TransactionType, max_length=50, default=TransactionType.EXPENSE)
    merchant = models.ForeignKey("Merchant", on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)
    # tags = models.ManyToManyField("Tag", related_name="transactions")
    account = models.ForeignKey("Account", on_delete=models.SET_NULL, null=True, blank=True,
                                related_name="transactions")

    def __str__(self):
        return f"{self.currency.currency_symbol}{self.amount} {self.name} for {self.date_of_transaction}"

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
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name}"

    class Meta:
        verbose_name_plural = "Merchants"
        verbose_name = "Merchant"


class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    type = models.CharField(choices=CategoryType, max_length=50)

    def __str__(self):
        return f"{self.name} ({self.type})"

    class Meta:
        verbose_name_plural = "Categories"
        verbose_name = "Category"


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
            return f"{self.provider} {self.name} Account"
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

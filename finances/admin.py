from django.contrib import admin

from .models import Transaction, Currency, Merchant, Category, RecurringTransaction, Account, AccountGroup, RecurringTransactionReminder


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'name',
        'description',
        'amount',
        'date_created',
        'last_updated',
        'paid_on',
        'is_paid',
        'category',
        'recurrence',
        'merchant',
        'notes',
        'account',
    )
    list_filter = (
        'user',
        'date_created',
        'last_updated',
        'paid_on',
        'is_paid',
        'category',
        'recurrence',
        'merchant',
        'account',
    )
    search_fields = ('name',)


@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'currency_code', 'currency_symbol')
    search_fields = ('name',)


@admin.register(Merchant)
class MerchantAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'name', 'description')
    list_filter = ('user',)
    search_fields = ('name',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'name', 'description', 'type')
    list_filter = ('user',)
    search_fields = ('name',)


@admin.register(RecurringTransaction)
class RecurringTransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'name',
        'description',
        'frequency',
        'due_date',
    )
    list_filter = ('user', 'due_date')
    search_fields = ('name',)


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'name',
        'group',
        'balance',
        'currency',
        'created',
        'provider',
    )
    list_filter = ('user', 'group', 'currency', 'created')
    search_fields = ('name',)


@admin.register(AccountGroup)
class AccountGroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description')
    search_fields = ('name',)


@admin.register(RecurringTransactionReminder)
class RecurringTransactionReminderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'recurring_transaction',
        'date_of_reminder',
        'transaction',
        'transaction_completed',
    )
    list_filter = (
        'recurring_transaction',
        'date_of_reminder',
        'transaction',
        'transaction_completed',
    )
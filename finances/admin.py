from django.contrib import admin

from .models import Transaction, Currency, Merchant, Category, Account, AccountGroup


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'name',
        'description',
        'amount',
        'currency',
        'date_of_transaction',
        'last_updated',
        'category',
        'frequency',
        'type',
        'merchant',
        'notes',
        'account',
    )
    list_filter = (
        'user',
        'currency',
        'date_of_transaction',
        'last_updated',
        'category',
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
    list_display = ('id', 'name', 'description')
    search_fields = ('name',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description', 'type')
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

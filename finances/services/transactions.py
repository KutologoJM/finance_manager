from finances.models import Transaction, Account, TransactionType
from enum import Enum, auto


class TransactionStatuses(Enum):
    UNPAID = auto()
    NO_RECIPIENT = auto()
    UNSUPPORTED = auto()
    SUCCESS = auto()
    PENDING = auto()

def update_balance(transaction: Transaction, receiver_account: Account = None):
    if not transaction.is_paid:
        return TransactionStatuses.UNPAID
    account = transaction.account
    # todo need a check to ensure that the given state payment vs transfer matches the category type
    if transaction.category.type == TransactionType.EXPENSE:
        account.balance -= transaction.amount
    elif transaction.category.type == TransactionType.INCOME:
        account.balance += transaction.amount
    elif transaction.category.type == TransactionType.TRANSFER and receiver_account is not None:
        account.balance -= transaction.amount
        receiver_account.balance += transaction.amount
    elif transaction.category.type == TransactionType.TRANSFER and receiver_account is None:
        return TransactionStatuses.NO_RECIPIENT
    else:
        return f"{TransactionStatuses.UNSUPPORTED}: {transaction.category.type}"
    account.save()

    return TransactionStatuses.SUCCESS


def process_recurrence(transaction: Transaction):
    pass


class TransactionProcessor:

    def __init__(self, transaction, receiver_account):
        self.transaction = transaction
        transaction.save()
        self.receiver_account = receiver_account

    def main(self):
        if self.transaction.recurrence:
            process_recurrence(self.transaction)
        if self.transaction.is_paid:
            status = update_balance(self.transaction, self.receiver_account)
            if status == TransactionStatuses.SUCCESS:
                return TransactionStatuses.SUCCESS
            else:
                return f"Status: {status}"
        else:
            return f"Status: {TransactionStatuses.PENDING}"

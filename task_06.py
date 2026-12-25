import random
import threading
import time
from contextlib import nullcontext


class BankAccount:
    def __init__(self, balance, protected):
        self.balance = balance
        self.lock = threading.Lock() if protected else nullcontext()
        self.journal = []

    def deposit(self, amount):
        with self.lock:
            balance = self.balance
            time.sleep(0.005)
            self.balance = balance + amount
            self.journal.append(("Пополнение", amount, amount, self.balance))

    def withdraw(self, amount):
        with self.lock:
            balance = self.balance
            if amount > balance:
                self.journal.append(("Отказ", amount, 0, balance))
            else:
                time.sleep(0.005)
                self.balance = balance - amount
                self.journal.append(("Снятие", amount, -amount, self.balance))


def run(protected):
    initial = 5000
    account = BankAccount(initial, protected)
    operations = [(account.deposit, 500)] * 5
    operations += [(account.withdraw, 700)] * 10
    operations += [(account.withdraw, 300)] * 5
    random.Random(6).shuffle(operations)
    threads = [threading.Thread(target=method, args=(amount,)) for method, amount in operations]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    print(f"Начальный баланс: {initial} руб.")
    expected = initial
    journal_ok = len(account.journal) == len(operations)
    for status, amount, change, balance in account.journal:
        expected += change
        journal_ok = journal_ok and balance == expected and balance >= 0
        print(f"{status}: {amount} руб., остаток {balance} руб.")
    journal_ok = journal_ok and account.balance == expected
    print(f"Итоговый баланс: {account.balance} руб.")
    print(f"По журналу операций: {expected} руб.")
    print("Журнал сходится:", journal_ok)
    if protected:
        assert journal_ok


if __name__ == "__main__":
    print("Без блокировки")
    run(False)
    print("\nС блокировкой")
    run(True)
    print("Без блокировки потоки используют устаревшие остатки и могут перезаписать изменения друг друга.")

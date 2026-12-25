import threading
import time
from contextlib import nullcontext


print_lock = threading.Lock()


class BankAccount:
    def __init__(self, balance, protected):
        self.balance = balance
        self.lock = threading.Lock() if protected else nullcontext()

    def withdraw(self, amount):
        with self.lock:
            success = amount <= self.balance
            if success:
                time.sleep(0.01)
                self.balance -= amount
                message = f"Снято {amount} руб., остаток {self.balance} руб."
            else:
                message = f"Снятие {amount} руб. отклонено"
        with print_lock:
            print(message)
        return success


def run(protected):
    initial = 10_000
    amount = 1000
    account = BankAccount(initial, protected)
    results = [None] * 20
    barrier = threading.Barrier(len(results))

    def worker(index):
        barrier.wait()
        results[index] = account.withdraw(amount)

    threads = [threading.Thread(target=worker, args=(index,)) for index in range(len(results))]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    successful = sum(results)
    rejected = len(results) - successful
    expected = initial - successful * amount
    print(f"Начальный баланс: {initial} руб.")
    print(f"Успешных операций: {successful}, отклонённых: {rejected}")
    print(f"Итоговый баланс: {account.balance} руб. По операциям: {expected} руб.")
    print("Баланс допустим:", account.balance >= 0 and account.balance == expected)
    if protected:
        assert successful == rejected == 10 and account.balance == expected == 0


if __name__ == "__main__":
    print("Без блокировки")
    run(False)
    print("\nС блокировкой")
    run(True)

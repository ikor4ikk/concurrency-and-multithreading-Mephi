import threading


class BankAccount:
    def __init__(self, balance, lock):
        self.balance = balance
        self.lock = lock

    def get_balance(self):
        with self.lock:
            return self.balance

    def withdraw(self, amount):
        with self.lock:
            if amount > self.balance:
                return False
            self.balance -= amount
            return True

    def withdraw_with_report(self, amount):
        with self.lock:
            print(f"Запрошено снятие {amount} руб.")
            success = self.withdraw(amount)
            balance = self.get_balance()
            print("Снятие выполнено" if success else "Снятие отклонено")
            print(f"Остаток: {balance} руб.")
            return success, balance


def main():
    print("Вариант с RLock")
    account = BankAccount(5000, threading.RLock())
    report = account.withdraw_with_report(700)
    assert report == (True, 4300)

    print("\nВариант с Lock")
    account = BankAccount(5000, threading.Lock())
    thread = threading.Thread(target=account.withdraw_with_report, args=(700,), daemon=True)
    thread.start()
    thread.join(timeout=0.5)
    assert thread.is_alive()
    print("Поток не завершился: он ждёт блокировку, которую уже держит.")
    print("RLock разрешает тому же потоку захватить блокировку повторно во вложенных методах.")


if __name__ == "__main__":
    main()

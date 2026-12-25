import multiprocessing as mp
import time
from contextlib import nullcontext


def withdraw(balance, amount, lock, barrier, results):
    successful = 0
    guard = lock if lock is not None else nullcontext()
    barrier.wait()
    for _ in range(100):
        with guard:
            current = balance.value
            if current >= amount:
                time.sleep(0.001)
                balance.value = current - amount
                successful += 1
    results.put(successful)


def run(protected):
    initial = 100_000
    amount = 100
    balance = mp.Value("i", initial, lock=False)
    lock = mp.Lock() if protected else None
    results = mp.Queue()
    barrier = mp.Barrier(10)
    processes = [
        mp.Process(target=withdraw, args=(balance, amount, lock, barrier, results))
        for _ in range(10)
    ]
    for process in processes:
        process.start()
    successful = sum(results.get(timeout=60) for _ in processes)
    for process in processes:
        process.join()
        assert process.exitcode == 0
    results.close()

    total = len(processes) * 100
    rejected = total - successful
    expected = initial - successful * amount
    print(f"Начальный баланс: {initial} руб.")
    print(f"Успешных операций: {successful}, отклонённых: {rejected}")
    print(f"Итоговый баланс: {balance.value} руб. По операциям: {expected} руб.")
    print("Баланс сходится:", balance.value == expected)
    assert balance.value >= 0
    if protected:
        assert successful == total and rejected == 0 and balance.value == expected == 0


if __name__ == "__main__":
    print("Без блокировки")
    run(False)
    print("\nС блокировкой")
    run(True)
    print("Без Lock процессы могут прочитать один остаток и записать одинаковое новое значение. Одно из снятий тогда теряется.")

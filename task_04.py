import threading
import time
from statistics import mean


counter = 0
lock = threading.Lock()


def increment():
    global counter
    for step in range(100_000):
        with lock:
            value = counter
            if step % 1000 == 0:
                time.sleep(0.001)
            counter = value + 1


def increment_unlocked():
    global counter
    for step in range(100_000):
        value = counter
        if step % 1000 == 0:
            time.sleep(0.001)
        counter = value + 1


def run(worker):
    global counter
    counter = 0
    threads = [threading.Thread(target=worker) for _ in range(5)]
    start = time.perf_counter()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return time.perf_counter() - start


def main():
    expected = 500_000
    for worker, name in ((increment_unlocked, "Без Lock"), (increment, "С Lock")):
        times = []
        for attempt in range(1, 4):
            times.append(run(worker))
            print(f"{name}, запуск {attempt}: {counter} из {expected}, {times[-1]:.3f} с")
            if worker == increment:
                assert counter == expected
        print(f"Среднее время: {mean(times):.3f} с")
    print("Lock защищает чтение, сложение и запись. Блок with освобождает Lock даже при исключении.")
    print("В варианте с Lock потоки ждут друг друга, в том числе во время искусственной задержки.")


if __name__ == "__main__":
    main()

import threading
import time
from statistics import mean


counter = 0


def increment(delayed):
    global counter
    for step in range(100_000):
        value = counter
        if delayed and step % 1000 == 0:
            time.sleep(0.001)
        counter = value + 1


def run(delayed):
    global counter
    counter = 0
    threads = [threading.Thread(target=increment, args=(delayed,)) for _ in range(5)]
    start = time.perf_counter()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return time.perf_counter() - start


def main():
    expected = 500_000
    for delayed, name in ((False, "Без задержки"), (True, "С задержкой")):
        times = []
        for attempt in range(1, 4):
            times.append(run(delayed))
            assert 0 < counter <= expected
            print(f"{name}, запуск {attempt}: {counter} из {expected}, потеряно {expected - counter}")
        print(f"Среднее время: {mean(times):.3f} с")
    print("Критическая секция состоит из чтения counter, прибавления единицы и записи нового значения.")
    print("Два потока могут прочитать одно значение и записать одинаковый результат. Одно увеличение теряется.")


if __name__ == "__main__":
    main()

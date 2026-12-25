import threading
import time
from concurrent.futures import ThreadPoolExecutor
from statistics import mean


def run(mode):
    numbers = range(1, 11)
    intervals = [None] * len(numbers)
    print_lock = threading.Lock()

    def download(number):
        name = f"file_{number}.txt"
        start = time.perf_counter()
        with print_lock:
            print(f"{name}: начало загрузки")
        time.sleep(0.2 + 0.1 * (number % 4))
        end = time.perf_counter()
        intervals[number - 1] = start, end
        with print_lock:
            print(f"{name}: загрузка завершена")
        return name, end - start

    results = [None] * len(numbers)

    def worker(number):
        results[number - 1] = download(number)

    start = time.perf_counter()
    if mode == "Последовательно":
        results = [download(number) for number in numbers]
    elif mode == "Потоки":
        threads = [threading.Thread(target=worker, args=(number,)) for number in numbers]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    else:
        with ThreadPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(download, numbers))
    elapsed = time.perf_counter() - start

    events = []
    for begin, end in intervals:
        events.extend(((begin, 1), (end, -1)))
    active = 0
    peak = 0
    for _, change in sorted(events):
        active += change
        peak = max(peak, active)
    assert [name for name, _ in results] == [f"file_{number}.txt" for number in numbers]
    assert 1 <= peak <= {"Последовательно": 1, "Потоки": 10, "Пул потоков": 3}[mode]
    for name, duration in results:
        print(f"{name}: {duration:.3f} с")
    print(f"Максимум одновременно: {peak}. Общее время: {elapsed:.3f} с")
    return elapsed


def main():
    for mode in ("Последовательно", "Потоки", "Пул потоков"):
        times = []
        for attempt in range(1, 4):
            print(f"\n{mode}, запуск {attempt}")
            times.append(run(mode))
        print(f"Среднее время: {mean(times):.3f} с")
    print("В пуле работают до трёх загрузок. Остальные стоят в очереди, поэтому одновременно занято меньше потоков и соединений.")


if __name__ == "__main__":
    main()

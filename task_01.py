import threading
import time
from statistics import mean


print_lock = threading.Lock()


def task_a():
    start = time.perf_counter()
    with print_lock:
        print("task_a: начало")
    time.sleep(3)
    end = time.perf_counter()
    with print_lock:
        print("task_a: конец")
    return start, end


def task_b():
    start = time.perf_counter()
    with print_lock:
        print("task_b: начало")
    time.sleep(5)
    end = time.perf_counter()
    with print_lock:
        print("task_b: конец")
    return start, end


def run(concurrent, program_start):
    results = [None, None]

    def worker(index, task):
        results[index] = task()

    start = time.perf_counter()
    if concurrent:
        threads = [
            threading.Thread(target=worker, args=(0, task_a)),
            threading.Thread(target=worker, args=(1, task_b)),
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    else:
        results = [task_a(), task_b()]
    elapsed = time.perf_counter() - start

    first, second = results
    assert first[1] - first[0] >= 3 and second[1] - second[0] >= 5
    if concurrent:
        assert second[0] < first[1] and first[0] < second[1]
    else:
        assert first[1] <= second[0]

    rows = {}
    for index, (begin, end) in enumerate(results):
        for moment, event in ((begin, "START"), (end, "END")):
            timestamp = round(moment - program_start, 1)
            rows.setdefault(timestamp, ["", ""])[index] = event
    print("Время от запуска | task_a | task_b")
    print("-----------------+--------+--------")
    for moment, (event_a, event_b) in sorted(rows.items()):
        print(f"{moment:16.1f} | {event_a:6} | {event_b:6}")
    print("Диаграмма:")
    for name, (begin, end) in zip(("task_a", "task_b"), results):
        offset = " " * round((begin - start) * 3)
        bar = "=" * round((end - begin) * 3)
        print(f"{name}: {offset}[{bar}] {begin - program_start:.1f}–{end - program_start:.1f} с")
    print(f"Общее время: {elapsed:.3f} с")
    return elapsed


def main():
    program_start = time.perf_counter()
    for concurrent, name in ((False, "Последовательно"), (True, "Конкурентно")):
        times = []
        for attempt in range(1, 4):
            print(f"\n{name}, запуск {attempt}")
            times.append(run(concurrent, program_start))
        print(f"Среднее время: {mean(times):.3f} с")
    print("Последовательно задержки складываются. В двух потоках они перекрываются, поэтому общее время близко к 5 с.")


if __name__ == "__main__":
    main()

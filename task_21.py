import asyncio
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from statistics import mean


def task(number):
    start = time.perf_counter()
    time.sleep(2)
    return number, start, time.perf_counter()


async def async_task(number):
    start = time.perf_counter()
    await asyncio.sleep(2)
    return number, start, time.perf_counter()


async def async_run(numbers):
    return await asyncio.gather(*(async_task(number) for number in numbers))


def thread_run(numbers):
    results = [None] * len(numbers)

    def worker(number):
        results[number - 1] = task(number)

    threads = [threading.Thread(target=worker, args=(number,)) for number in numbers]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results


def pool_run(numbers):
    with ThreadPoolExecutor(max_workers=10) as pool:
        return list(pool.map(task, numbers))


def run(name, method):
    numbers = range(1, 11)
    start = time.perf_counter()
    results = method(numbers)
    elapsed = time.perf_counter() - start
    assert [number for number, _, _ in results] == list(numbers)
    print(f"\n{name}")
    for number, begin, end in results:
        assert end - begin >= 2
        offset = " " * round((begin - start) * 2)
        bar = "=" * round((end - begin) * 2)
        print(f"{number:2d}: {offset}[{bar}] {begin - start:.2f}–{end - start:.2f} с")
    print(f"Время: {elapsed:.3f} с")
    return elapsed


def main():
    methods = [
        ("Последовательно", lambda numbers: list(map(task, numbers))),
        ("threading", thread_run),
        ("ThreadPoolExecutor", pool_run),
        ("asyncio", lambda numbers: asyncio.run(async_run(numbers))),
    ]
    times = {}
    for name, method in methods:
        times[name] = mean(run(name, method) for _ in range(3))
    print(f"\n{'Способ выполнения':20} | Среднее время, с")
    print("-" * 40)
    for name, elapsed in times.items():
        print(f"{name:20} | {elapsed:.3f}")
    print("Последовательный запуск подходит для простых действий и задач, зависящих друг от друга.")
    print("Потоки подходят для одновременных вызовов блокирующих функций ввода-вывода.")
    print("Пул переиспользует потоки и удобен для большого числа однотипных задач.")
    print("asyncio подходит для большого числа операций ожидания с асинхронными библиотеками.")


if __name__ == "__main__":
    main()

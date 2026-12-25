import asyncio
import multiprocessing as mp
import threading
from statistics import mean
from time import perf_counter


def calculate(number):
    total = 0
    for _ in range(3):
        for value in range(1, number + 1):
            square = value * value
            total += square + square * value
    return total


def run_threads(numbers):
    results = [None] * len(numbers)

    def worker(index, number):
        results[index] = calculate(number)

    threads = [
        threading.Thread(target=worker, args=(index, number))
        for index, number in enumerate(numbers)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results


def run_processes(numbers):
    with mp.Pool(processes=4) as pool:
        return pool.map(calculate, numbers)


async def async_calculate(number):
    return calculate(number)


async def run_async(numbers):
    return await asyncio.gather(*(async_calculate(number) for number in numbers))


def main():
    numbers = (700_000, 850_000, 1_000_000, 1_150_000)
    expected = [
        3 * (number * (number + 1) * (2 * number + 1) // 6 + (number * (number + 1) // 2) ** 2)
        for number in numbers
    ]
    methods = [
        ("Последовательно", lambda: list(map(calculate, numbers))),
        ("threading", lambda: run_threads(numbers)),
        ("multiprocessing", lambda: run_processes(numbers)),
        ("asyncio", lambda: asyncio.run(run_async(numbers))),
    ]
    times = {name: [] for name, _ in methods}
    for attempt in range(1, 4):
        print(f"\nЗапуск {attempt}")
        for name, method in methods:
            start = perf_counter()
            results = method()
            elapsed = perf_counter() - start
            times[name].append(elapsed)
            assert results == expected
            print(f"{name:16}: {elapsed:.3f} с, результаты {results}")
    print("\nСреднее время")
    for name, durations in times.items():
        print(f"{name:16}: {mean(durations):.3f} с")
    print("В обычном CPython процессы могут выполнять вычисления на разных ядрах. На коротких задачах их запуск может занять больше времени, чем сами вычисления.")
    print("Потоки с GIL и корутины в одном цикле подходят прежде всего для ввода-вывода. Здесь функции целиком заняты вычислениями.")


if __name__ == "__main__":
    main()

import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from math import factorial
from statistics import mean
from time import perf_counter


def calculate_factorial(number):
    return factorial(number)


def safe_factorial(number):
    try:
        return number, calculate_factorial(number), None
    except (ValueError, TypeError) as error:
        return number, None, str(error)


def worker(number, results):
    results.put(safe_factorial(number))


def run_processes(numbers):
    results = mp.Queue()
    processes = [mp.Process(target=worker, args=(number, results)) for number in numbers]
    for process in processes:
        process.start()
    values = [results.get(timeout=60) for _ in processes]
    for process in processes:
        process.join()
        assert process.exitcode == 0
    results.close()
    return sorted(values)


def run_pool(numbers):
    with ProcessPoolExecutor(max_workers=4) as pool:
        return list(pool.map(safe_factorial, numbers))


def main():
    numbers = list(range(2000, 12_000, 500))
    methods = [
        ("Последовательно", lambda: list(map(safe_factorial, numbers))),
        ("Отдельные процессы", lambda: run_processes(numbers)),
        ("Пул из 4 процессов", lambda: run_pool(numbers)),
    ]
    times = {name: [] for name, _ in methods}
    for attempt in range(1, 4):
        results = []
        print(f"\nЗапуск {attempt}")
        for name, method in methods:
            start = perf_counter()
            results.append(method())
            times[name].append(perf_counter() - start)
            print(f"{name}: {times[name][-1]:.3f} с")
        assert results[0] == results[1] == results[2]
        assert [number for number, _, _ in results[0]] == numbers
        for number, value, error in results[0]:
            if error is None:
                print(f"{number}! получен, размер {value.bit_length()} бит")
            else:
                print(f"Ошибка при вычислении {number}!: {error}")
    for name, durations in times.items():
        print(f"{name}, среднее: {mean(durations):.3f} с")
    print("Отдельный запуск создаёт 20 процессов. Пул создаёт четыре и повторно использует их для следующих чисел.")


if __name__ == "__main__":
    main()

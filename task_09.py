import multiprocessing as mp
from statistics import mean
from time import perf_counter


def calculate(number):
    return sum(value * value for value in range(1, number + 1))


def worker(number, results):
    results.put((number, calculate(number)))


def run_processes(numbers):
    results = mp.Queue()
    processes = [mp.Process(target=worker, args=(number, results)) for number in numbers]
    for process in processes:
        process.start()
    values = dict(results.get(timeout=60) for _ in processes)
    for process in processes:
        process.join()
        assert process.exitcode == 0
    results.close()
    return values


def main():
    numbers = (1_000_000, 1_200_000, 1_400_000, 1_600_000)
    sequential_times = []
    parallel_times = []
    for attempt in range(1, 4):
        start = perf_counter()
        sequential = {number: calculate(number) for number in numbers}
        sequential_times.append(perf_counter() - start)
        start = perf_counter()
        parallel = run_processes(numbers)
        parallel_times.append(perf_counter() - start)
        assert sequential == parallel
        assert all(result == number * (number + 1) * (2 * number + 1) // 6 for number, result in parallel.items())
        print(f"Запуск {attempt}: последовательно {sequential_times[-1]:.3f} с, процессы {parallel_times[-1]:.3f} с")
        for number in numbers:
            print(f"  От 1 до {number}: {parallel[number]}")
    print(f"Среднее последовательно: {mean(sequential_times):.3f} с")
    print(f"Среднее через процессы: {mean(parallel_times):.3f} с")
    print("Короткие вычисления могут быстрее закончиться последовательно: запуск процессов и обмен результатами тоже занимают время.")


if __name__ == "__main__":
    main()

import multiprocessing as mp
import random
from statistics import mean
from time import perf_counter


def process_chunk(data):
    return min(data), max(data), sum(data)


def worker(index, data, results):
    results.put((index, process_chunk(data)))


def combine(results):
    lowest = min(low for low, _, _ in results)
    highest = max(high for _, high, _ in results)
    total = sum(part_sum for _, _, part_sum in results)
    return lowest, highest, total


def run_processes(chunks):
    results = mp.Queue()
    processes = [
        mp.Process(target=worker, args=(index, chunk, results))
        for index, chunk in enumerate(chunks)
    ]
    for process in processes:
        process.start()
    parts = dict(results.get(timeout=60) for _ in processes)
    for process in processes:
        process.join()
        assert process.exitcode == 0
    results.close()
    return [parts[index] for index in range(len(chunks))]


def main():
    data = random.choices(range(-100, 101), k=10_000_000)
    size = len(data) // 4
    chunks = [data[index * size:(index + 1) * size] for index in range(4)]
    expected = process_chunk(data)
    sequential_times = []
    parallel_times = []
    for attempt in range(1, 4):
        start = perf_counter()
        sequential_parts = [process_chunk(chunk) for chunk in chunks]
        sequential = combine(sequential_parts)
        sequential_times.append(perf_counter() - start)
        start = perf_counter()
        parallel_parts = run_processes(chunks)
        parallel = combine(parallel_parts)
        parallel_times.append(perf_counter() - start)
        assert sequential_parts == parallel_parts
        assert sequential == parallel == expected
        print(f"Запуск {attempt}: последовательно {sequential_times[-1]:.3f} с, процессы {parallel_times[-1]:.3f} с")
        print(f"Минимум: {parallel[0]}, максимум: {parallel[1]}, сумма: {parallel[2]}")
    sequential_average = mean(sequential_times)
    parallel_average = mean(parallel_times)
    print(f"Среднее последовательно: {sequential_average:.3f} с")
    print(f"Среднее через процессы: {parallel_average:.3f} с")
    print(f"Ускорение параллельного варианта: {sequential_average / parallel_average:.2f} раза")
    print("В параллельном варианте часть времени уходит на запуск процессов и передачу частей списка.")


if __name__ == "__main__":
    main()

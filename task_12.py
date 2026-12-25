from concurrent.futures import ProcessPoolExecutor
from statistics import mean
from time import perf_counter


def simulate(town):
    population, infected = town
    for _ in range(1000):
        infected = min(population, infected + 1 + infected // 500)
    return infected


def main():
    print("Условная модель: за шаг прибавляем 1 и ещё 1 на каждые 500 заражённых, в пределах населения.")
    for count in (10, 100, 1000):
        towns = [(2000 + index * 10, 5 + index % 20) for index in range(count)]
        sequential_times = []
        parallel_times = []
        print(f"\nНаселённых пунктов: {count}")
        for attempt in range(1, 4):
            start = perf_counter()
            sequential = list(map(simulate, towns))
            sequential_times.append(perf_counter() - start)
            start = perf_counter()
            with ProcessPoolExecutor(max_workers=4) as pool:
                parallel = list(pool.map(simulate, towns, chunksize=10))
            parallel_times.append(perf_counter() - start)
            assert sequential == parallel
            assert all(initial <= result <= population for (population, initial), result in zip(towns, parallel))
            print(f"Запуск {attempt}: последовательно {sequential_times[-1]:.3f} с, процессы {parallel_times[-1]:.3f} с")
        for index, ((population, initial), result) in enumerate(zip(towns[:3], parallel[:3]), 1):
            print(f"Пункт {index}: население {population}, заражённых было {initial}, стало {result}")
        print(f"Всего заражённых по завершении: {sum(parallel)}")
        print(f"Среднее последовательно: {mean(sequential_times):.3f} с")
        print(f"Среднее через пул: {mean(parallel_times):.3f} с")
    print("С ростом числа пунктов растёт объём вычислений. На небольших наборах заметную часть времени занимает запуск пула.")


if __name__ == "__main__":
    main()

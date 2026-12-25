import asyncio
from statistics import mean
from time import perf_counter


async def task_a():
    start = perf_counter()
    print("task_a: начало")
    await asyncio.sleep(3)
    print("task_a: конец")
    return start, perf_counter()


async def task_b():
    start = perf_counter()
    print("task_b: начало")
    await asyncio.sleep(5)
    print("task_b: конец")
    return start, perf_counter()


async def run(concurrent, program_start):
    start = perf_counter()
    if concurrent:
        first, second = await asyncio.gather(task_a(), task_b())
    else:
        first = await task_a()
        second = await task_b()
    elapsed = perf_counter() - start

    assert first[1] - first[0] >= 3
    assert second[1] - second[0] >= 5
    if concurrent:
        assert second[0] < first[1]
    else:
        assert first[1] <= second[0]

    print("Диаграмма (время указано от запуска программы)")
    for name, (begin, end) in zip(("task_a", "task_b"), (first, second)):
        offset = " " * round((begin - start) * 3)
        bar = "=" * round((end - begin) * 3)
        print(f"{name}: {offset}[{bar}] {begin - program_start:.1f}–{end - program_start:.1f} с")
    print(f"Общее время: {elapsed:.3f} с")
    return elapsed


async def main():
    program_start = perf_counter()
    for concurrent, name in ((False, "Последовательно"), (True, "Через gather")):
        times = []
        for attempt in range(1, 4):
            print(f"\n{name}, запуск {attempt}")
            times.append(await run(concurrent, program_start))
        print(f"Среднее время: {mean(times):.3f} с")
    print("Как и в задаче 1 с потоками, вместо примерно 8 с получаем 5 с.")
    print("Во время await цикл переключается на другую корутину. Вычисления в одном потоке выполняются по очереди.")


if __name__ == "__main__":
    asyncio.run(main())

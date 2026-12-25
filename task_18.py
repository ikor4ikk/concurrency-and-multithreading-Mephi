import asyncio
import random
from contextlib import nullcontext
from statistics import mean
from time import perf_counter


requests = {}


async def fetch_data(source_id):
    delay, failed = requests[source_id]
    print(f"Запрос к источнику {source_id}")
    await asyncio.sleep(delay)
    if failed:
        raise RuntimeError("источник недоступен")
    return source_id, f"Данные источника {source_id}"


async def run(source_ids, limit):
    guard = asyncio.Semaphore(limit) if limit else nullcontext()
    active = 0
    peak = 0

    async def fetch(source_id):
        nonlocal active, peak
        async with guard:
            active += 1
            peak = max(peak, active)
            try:
                return await fetch_data(source_id)
            finally:
                active -= 1

    start = perf_counter()
    results = await asyncio.gather(*(fetch(source_id) for source_id in source_ids), return_exceptions=True)
    elapsed = perf_counter() - start
    failed = []
    print("Успешные запросы:")
    for source_id, result in zip(source_ids, results):
        if isinstance(result, RuntimeError):
            failed.append(source_id)
        else:
            assert result[0] == source_id
            print(*result)
    assert active == 0 and peak == (limit or len(source_ids))
    assert failed == [source_id for source_id in source_ids if requests[source_id][1]]
    print("Источники с ошибками:", failed)
    print(f"Максимум одновременно: {peak}. Время: {elapsed:.3f} с")
    return elapsed, failed


async def main():
    source_ids = range(1, 11)
    times = [[], []]
    for attempt in range(1, 4):
        for source_id in source_ids:
            requests[source_id] = random.uniform(1, 5), random.random() < 0.3
        print(f"\nЗапуск {attempt}, все запросы сразу")
        elapsed, first_errors = await run(source_ids, None)
        times[0].append(elapsed)
        print(f"\nЗапуск {attempt}, до четырёх запросов")
        elapsed, second_errors = await run(source_ids, 4)
        times[1].append(elapsed)
        assert first_errors == second_errors
    print(f"Среднее время без ограничения: {mean(times[0]):.3f} с")
    print(f"Среднее время с ограничением: {mean(times[1]):.3f} с")


if __name__ == "__main__":
    asyncio.run(main())

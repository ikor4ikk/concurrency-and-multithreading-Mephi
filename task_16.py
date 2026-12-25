import asyncio
import random
from statistics import mean
from time import perf_counter


delays = {}


async def process_order(order_id):
    print(f"Заказ {order_id}: начало")
    await asyncio.sleep(delays[order_id])
    return order_id, "обработан"


async def run(order_ids, concurrent):
    started = []
    finished = []

    async def handle(order_id):
        started.append(order_id)
        result = await process_order(order_id)
        finished.append(order_id)
        return result

    start = perf_counter()
    if concurrent:
        results = await asyncio.gather(*(handle(order_id) for order_id in order_ids))
    else:
        results = [await handle(order_id) for order_id in order_ids]
    elapsed = perf_counter() - start
    assert sorted(started) == sorted(finished) == list(order_ids)
    print("Начали:", started)
    print("Закончили:", finished)
    for order_id, status in results:
        print(f"Заказ {order_id}: {status}")
    print(f"Время: {elapsed:.3f} с")
    return elapsed, results


async def main():
    order_ids = range(1, 11)
    times = [[], []]
    for attempt in range(1, 4):
        delays.update((order_id, random.uniform(1, 4)) for order_id in order_ids)
        print(f"\nЗапуск {attempt}, последовательно")
        elapsed, sequential = await run(order_ids, False)
        times[0].append(elapsed)
        print(f"\nЗапуск {attempt}, конкурентно")
        elapsed, concurrent = await run(order_ids, True)
        times[1].append(elapsed)
        assert sequential == concurrent
    print(f"Среднее время последовательно: {mean(times[0]):.3f} с")
    print(f"Среднее время конкурентно: {mean(times[1]):.3f} с")
    print("Заказы ждут разное время, поэтому заказ с меньшей задержкой может завершиться раньше.")


if __name__ == "__main__":
    asyncio.run(main())

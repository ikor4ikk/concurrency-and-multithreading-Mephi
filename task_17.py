import asyncio
import random
from statistics import mean
from time import perf_counter


async def run(delays, limit):
    semaphore = asyncio.Semaphore(limit)
    active = 0
    peak = 0

    async def process_order(order_id, delay):
        nonlocal active, peak
        async with semaphore:
            active += 1
            peak = max(peak, active)
            print(f"Заказ {order_id}: начало, выполняется {active}")
            await asyncio.sleep(delay)
            active -= 1
            print(f"Заказ {order_id}: завершён, выполняется {active}")
            return order_id

    start = perf_counter()
    results = await asyncio.gather(*(process_order(i, delay) for i, delay in enumerate(delays, 1)))
    elapsed = perf_counter() - start
    assert results == list(range(1, 16))
    assert active == 0 and peak == limit
    print(f"Максимум одновременно: {peak}. Время: {elapsed:.3f} с")
    return elapsed


async def main():
    limits = (1, 3, 5, 15)
    times = {limit: [] for limit in limits}
    for attempt in range(1, 4):
        delays = [random.uniform(1, 4) for _ in range(15)]
        for limit in limits:
            print(f"\nЗапуск {attempt}, ограничение {limit}")
            times[limit].append(await run(delays, limit))
    for limit in limits:
        print(f"Ограничение {limit:2d}, среднее время: {mean(times[limit]):.3f} с")
    print("Семафор пропускает заданное число заказов. Остальные ждут, пока освободится место.")


if __name__ == "__main__":
    asyncio.run(main())

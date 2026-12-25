import asyncio
import time
from statistics import mean


async def worker_a(blocking, events):
    events.append("A: начало")
    print(events[-1])
    if blocking:
        time.sleep(3)
    else:
        await asyncio.sleep(3)
    events.append("A: конец")
    print(events[-1])


async def worker_b(blocking, events):
    events.append("B: начало")
    print(events[-1])
    if blocking:
        time.sleep(3)
    else:
        await asyncio.sleep(3)
    events.append("B: конец")
    print(events[-1])


async def main():
    for blocking, name in ((True, "time.sleep"), (False, "asyncio.sleep")):
        times = []
        for attempt in range(1, 4):
            print(f"\n{name}, запуск {attempt}")
            events = []
            start = time.perf_counter()
            await asyncio.gather(worker_a(blocking, events), worker_b(blocking, events))
            times.append(time.perf_counter() - start)
            if blocking:
                assert events == ["A: начало", "A: конец", "B: начало", "B: конец"]
            else:
                assert events[:2] == ["A: начало", "B: начало"]
                assert sorted(events[2:]) == ["A: конец", "B: конец"]
            print(f"Время: {times[-1]:.3f} с")
        print(f"Среднее время: {mean(times):.3f} с")
    print("time.sleep останавливает поток событийного цикла. await asyncio.sleep даёт циклу выполнять другие корутины во время ожидания.")


if __name__ == "__main__":
    asyncio.run(main())

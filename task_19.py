import asyncio


async def worker(number):
    print(f"Задача {number}: выполняется")
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        print(f"Задача {number}: отменена")
        raise
    print(f"Задача {number}: завершена")
    return number


async def main():
    tasks = []
    for number in range(1, 6):
        tasks.append(asyncio.create_task(worker(number)))
        print(f"Задача {number}: создана")
    await asyncio.sleep(3)
    for task in tasks[:2]:
        task.cancel()
    results = await asyncio.gather(*tasks, return_exceptions=True)
    assert all(isinstance(result, asyncio.CancelledError) for result in results[:2])
    assert results[2:] == [3, 4, 5]
    for number, task in enumerate(tasks, 1):
        status = "отменена" if task.cancelled() else "завершена"
        print(f"Итог задачи {number}: {status}")
    print("cancel() запрашивает отмену. В корутине на точке await возникает CancelledError.")
    print("Корутина может освободить ресурсы и снова вызвать исключение, чтобы задача считалась отменённой.")


if __name__ == "__main__":
    asyncio.run(main())

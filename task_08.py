import threading
import time
from queue import Queue


print_lock = threading.Lock()


def producer(orders, first_id, product):
    for index in range(5):
        order = first_id + index, product, index + 1
        orders.put(order)
        with print_lock:
            print(f"Создан заказ {order[0]}: {product}, {order[2]} шт.")


def consumer(orders, number, done):
    while True:
        order = orders.get()
        try:
            if order is None:
                return
            order_id, product, amount = order
            time.sleep(0.1)
            done.append(order_id)
            with print_lock:
                print(f"Потребитель {number} обработал заказ {order_id}: {product}, {amount} шт.")
        finally:
            orders.task_done()


def main():
    orders = Queue()
    processed = [[], [], []]
    consumers = [
        threading.Thread(target=consumer, args=(orders, number, done))
        for number, done in enumerate(processed, 1)
    ]
    producers = [
        threading.Thread(target=producer, args=(orders, 1, "Ручка")),
        threading.Thread(target=producer, args=(orders, 6, "Тетрадь")),
    ]
    for thread in consumers + producers:
        thread.start()
    for thread in producers:
        thread.join()
    for _ in consumers:
        orders.put(None)
    orders.join()
    for thread in consumers:
        thread.join()
    ids = sorted(order_id for done in processed for order_id in done)
    assert ids == list(range(1, 11))
    print(f"Обработано заказов: {len(ids)}")
    print("Queue синхронизирует добавление и получение заказов, а join ждёт, пока потребители отметят все элементы обработанными.")


if __name__ == "__main__":
    main()

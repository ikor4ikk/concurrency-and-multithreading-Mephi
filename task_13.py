import multiprocessing as mp
import random


def summarize(values):
    total = sum(values)
    return total, total / len(values), min(values), max(values)


def show(values, result):
    ordered = sorted(values)
    total, average, low, high = result
    assert len(values) == 100
    assert total == sum(ordered) and average == total / 100
    assert (low, high) == (ordered[0], ordered[-1])
    print(f"Сумма: {total}, среднее: {average:.2f}, минимум: {low}, максимум: {high}", flush=True)


def send_pipe(connection):
    generator = random.Random(13)
    values = [generator.randint(1, 1000) for _ in range(100)]
    connection.send(values)
    result = connection.recv()
    connection.close()
    show(values, result)


def receive_pipe(connection):
    values = connection.recv()
    connection.send(summarize(values))
    connection.close()


def send_queue(requests, responses):
    generator = random.Random(13)
    values = [generator.randint(1, 1000) for _ in range(100)]
    requests.put(values)
    show(values, responses.get(timeout=30))


def receive_queue(requests, responses):
    values = requests.get(timeout=30)
    responses.put(summarize(values))


def main():
    print("Обмен через Pipe", flush=True)
    first_end, second_end = mp.Pipe()
    first = mp.Process(target=send_pipe, args=(first_end,))
    second = mp.Process(target=receive_pipe, args=(second_end,))
    first.start()
    second.start()
    first_end.close()
    second_end.close()
    first.join()
    second.join()
    assert first.exitcode == second.exitcode == 0

    print("\nОбмен через Queue", flush=True)
    requests = mp.Queue()
    responses = mp.Queue()
    first = mp.Process(target=send_queue, args=(requests, responses))
    second = mp.Process(target=receive_queue, args=(requests, responses))
    first.start()
    second.start()
    first.join()
    second.join()
    assert first.exitcode == second.exitcode == 0
    requests.close()
    responses.close()
    print("У Pipe два конца одного канала, по которому идут запрос и ответ.")
    print("У Queue здесь две очереди, по одной на каждое направление. Очередь также может принимать сообщения от нескольких процессов.")


if __name__ == "__main__":
    main()

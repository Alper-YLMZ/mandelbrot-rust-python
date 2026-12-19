"""Shows whether two Python threads can run the Rust module at the same time."""

import threading
import time

import mandel_rs

# max_iter=1000, so one call can takes about 300ms
ARGS = (800, 768, -2.0, 0.5, -1.2, 1.2, 1000)


def run():
    # image_counts_array runs on one CPU core
    mandel_rs.image_counts_array(*ARGS)


# one call
start = time.perf_counter()
run()
t_one = time.perf_counter() - start

# two calls, one after the other
start = time.perf_counter()
run()
run()
t_sequential = time.perf_counter() - start

# two calls in two threads, started at the same time
start = time.perf_counter()
threads = [threading.Thread(target=run) for _ in range(2)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
t_threads = time.perf_counter() - start

print(f"one call:                   {t_one * 1000:7.1f} ms")
print(f"two calls, one after other: {t_sequential * 1000:7.1f} ms")
print(f"two calls in two threads:   {t_threads * 1000:7.1f} ms")

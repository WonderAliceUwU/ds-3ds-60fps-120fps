"""Many places, a few emulators at once, and a watchdog: some messages cannot be entered from nowhere and hang the emulator inside one refresh.
A worker says "at N" before place N; if it says nothing for STALL seconds it is killed, the place is noted as hung, and another worker goes on."""
import queue
import subprocess
import sys
import threading
import time

STALL = 25


def run(cmd, n, jobs, stall=STALL):
    """cmd(list of indexes) -> argv of a worker that does them in order. Returns the indexes that hung."""
    q, hung, t0 = queue.Queue(), [], time.time()
    size = max(1, min(12, n // jobs // 2 + 1))
    for i in range(0, n, size):
        q.put(list(range(i, min(n, i + size))))

    def boss():
        while True:
            try:
                todo = q.get_nowait()
            except queue.Empty:
                return
            p = subprocess.Popen(cmd(todo), stdout=subprocess.PIPE, text=True)
            seen = [time.time(), None]

            def read():
                for line in p.stdout:
                    if line.startswith("at "):
                        seen[:] = [time.time(), int(line[3:])]
                    else:
                        print(line, end="", flush=True)
            r = threading.Thread(target=read)
            r.start()
            while p.poll() is None:
                time.sleep(.2)
                if time.time() - seen[0] > stall:
                    p.kill()
                    p.wait()
                    break
            r.join()
            if p.returncode and seen[1] is not None:
                hung.append(seen[1])
                rest = todo[todo.index(seen[1]) + 1:]
                if rest:
                    q.put(rest)
    ts = [threading.Thread(target=boss) for _ in range(jobs)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    print(f"{n} places in {time.time() - t0:.0f} s, hung {len(hung)}")
    return sorted(hung)


def at(i):
    print("at", i, flush=True)
    sys.stdout.flush()

# run loop, hurkens.py's "proof of a contradiction"
import multiprocessing as mp
import runpy


def run():
    b = runpy.run_path("hurkens.py")["b"]
    b.eval("loop")


if __name__ == "__main__":
    p = mp.Process(target=run)
    p.start()
    p.join(timeout=10)
    if p.is_alive():
        p.terminate()
        print("after 10 seconds, loop still runs")

# ---- Output ----
# after 10 seconds, loop still runs

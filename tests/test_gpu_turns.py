"""#361: pictures take the graphics card in turns. A lock alone let the live dream take it back after every picture,
and a clip made beside it waited for minutes; in turns, a picture that asks gets the card after at most the one
before it. No GPU: two threads stand in for the dream and the clip."""
import threading
import time


def test_two_painters_alternate(server):
    r = server.render
    order, stop = [], threading.Event()

    def paint(name, n=None):
        i = 0
        while not stop.is_set() and (n is None or i < n):
            with r._gpu_turn():
                order.append(name)
                time.sleep(0.005)                     # one picture
            i += 1

    dream = threading.Thread(target=paint, args=("dream",))
    dream.start()
    time.sleep(0.05)
    clip = threading.Thread(target=paint, args=("clip", 10))
    t0 = time.monotonic()
    clip.start()
    clip.join(5)
    took = time.monotonic() - t0
    stop.set()
    dream.join(5)
    assert not clip.is_alive()
    first = order.index("clip")
    during = order[first:first + 19]
    assert during.count("clip") == 10, during          # dream, clip, dream, clip … – never a run of the dream between
    assert took < 0.5, took                            # ten pictures beside the dream: about twenty pictures' time


def test_a_turn_inside_a_turn_does_not_wait_for_itself(server):
    r = server.render
    with r._gpu_turn():
        t0 = time.monotonic()
        with r._gpu_turn():
            pass
        assert time.monotonic() - t0 < 0.5
    assert not r._queue

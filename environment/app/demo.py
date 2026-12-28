"""An immutable example client. Run from the starter directory."""

from metric import Metric


def run():
    first, second = Metric(), Metric()
    first.update([(2, 1, 3), (0, 1, 1)])
    second.update([(2, 0, 2), (1, 0, 1)])
    print("Local:", first.compute(), second.compute())
    first.merge(second)
    print("Combined:", first.compute())
    print("Source:", second.compute())


if __name__ == "__main__":
    run()

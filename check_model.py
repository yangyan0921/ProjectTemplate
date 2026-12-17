"""Explore the finite abstraction in docs/formal.md, independent of SQLite."""
from itertools import product


def step(state, action):
    balance, available, loan = state
    if action == "borrow" and balance <= 50 and available:
        return balance, 0, 1
    if action == "pay":
        return 0, available, loan
    if action == "return" and loan:
        return balance, 1, 0
    return state


def check():
    transitions = 0
    for b, stock, a in product((0, 50, 51, 62), (0, 1), ("borrow", "pay", "return")):
        state = (b, stock, 1 - stock)
        after = step(state, a)
        assert sum(after[1:]) == 1 and min(after) >= 0
        if b > 50 and a == "borrow":
            assert state == after
        transitions += 1
    print(f"{transitions} transitions checked. Conservation and debt guard hold.")
    s = (62, 1, 0)
    for action in ("borrow", "pay", "borrow"):
        t = step(s, action)
        print(s, action, t)
        s = t


if __name__ == "__main__":
    check()


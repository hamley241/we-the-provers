def f1 (served year : Nat) : Nat := if 2 * year ≤ served then 1 else 2

def f2 (served year : Nat) : Nat := served + f1 served year * (4 * year)

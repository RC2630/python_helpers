from typing import Any, Callable, Never, TypeForm
from collections.abc import Sequence, Iterable
from itertools import groupby
from collections import defaultdict
from keyword import iskeyword
import builtins

def is_hashable(obj: Any) -> bool:
    try:
        hash(obj)
        return True
    except TypeError:
        return False

def is_hashable_seq[T](seq: Sequence[T], coarse: bool = False) -> bool:
    return is_hashable(
        seq[0]
        if coarse and len(seq) > 0
        else tuple(seq)
    )

def ordinal_number(n: int) -> str:
    s: str = str(n)
    if s.endswith(("11", "12", "13")):
        return s + "th"
    elif s.endswith("1"):
        return s + "st"
    elif s.endswith("2"):
        return s + "nd"
    elif s.endswith("3"):
        return s + "rd"
    else:
        return s + "th"
    
def multiplicative_number(n: int) -> str:
    if n == 1:
        return "once"
    elif n == 2:
        return "twice"
    elif n == 3:
        return "thrice"
    else:
        return f"{n} times"

def get_runs[T](l: list[T]) -> list[tuple[T, int]]:
    return [(value, len(list(group))) for value, group in groupby(l)]

def mark_requirements[**P, R](*requirements: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(f: Callable[P, R]) -> Callable[P, R]:
        requirements_docstring: str = f"REQUIRES: {', '.join(requirements)}"
        if f.__doc__ is None:
            f.__doc__ = requirements_docstring
        else:
            f.__doc__ += f"\n{requirements_docstring}"
        return f
    return decorator

def find_witness_if_any[T, W, S](
    iterable: Iterable[T],
    predicate: Callable[[T], bool],
    witness: Callable[[T], W] = lambda element: element,
    sentinel: S = None
) -> W | S:
    w: W | S = sentinel
    if any(
        predicate(element) and (w := witness(element)) is w
        for element in iterable
    ):
        return w
    else:
        return sentinel

type NestedDict[K, V] = dict[K, V | NestedDict[K, V]]
type StrictNestedDict[K] = NestedDict[K, Never]
type AnyNestedDict[K] = NestedDict[K, Any]

def make_nested_defaultdict[K, L](
    key_type: TypeForm[K] = Any,
    leaf_type: TypeForm[L] = Any
) -> NestedDict[K, L]:
    return defaultdict(make_nested_defaultdict)

def input_until_end[T](
    end_marker: str = "@END",
    prompt: str | None = None,
    map_func: Callable[[str], T] = str
) -> list[T]:
    if prompt is None:
        prompt = f"\nEnter your inputs, one item per line, use \"{end_marker}\" to terminate:\n"
    inputs: list[T] = []
    print(prompt)
    while (curr := input()) != end_marker:
        inputs.append(map_func(curr))
    return inputs

def can_assign_to(name: str) -> bool:
    return name.isidentifier() and not iskeyword(name) and name != "__debug__"

def name_exists(name: str, namespace: dict[str, Any]) -> bool:
    "for ordinary usage, pass `globals() | locals()` for the `namespace` argument"
    return name in namespace or name in vars(builtins)

def assign_to(name: str, value: Any, namespace: dict[str, Any]) -> None:
    "for ordinary usage, pass `globals()` for the `namespace` argument"
    if not can_assign_to(name):
        raise ValueError(f"the name \"{name}\" cannot be assigned to")
    namespace[name] = value

def assign_if_not_exist(
    name: str, value: Any,
    exist_check_namespace: dict[str, Any], assign_namespace: dict[str, Any]
) -> None:
    if not name_exists(name, exist_check_namespace):
        assign_to(name, value, assign_namespace)
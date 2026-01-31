def operation(a: int | None, b: int | None) -> int | None:
    if a is None or b is None:
        return None
    return a + b
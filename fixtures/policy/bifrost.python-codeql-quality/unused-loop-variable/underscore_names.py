def tuple_unpacking(pairs, out):
    # Near miss: `_key` is marked as unused.
    for _key, value in pairs:
        row = build(value)
        out.write(row)


def single_target(items, out):
    # Near miss: the whole target is marked as unused.
    for _item in items:
        row = build(out)
        out.write(row)


def bare_underscore(items, out):
    # Near miss: CodeQL ignores `_` too.
    for _ in items:
        row = build(out)
        out.write(row)


def trailing_underscore(items, out):
    # Positive: only a leading underscore marks a name as unused.
    for item_ in items:
        row = build(out)
        out.write(row)


def unmarked_name(items, out):
    # Positive: the same body as the near misses, with nothing to mark `item` as unused.
    for item in items:
        row = build(out)
        out.write(row)


def unmarked_tuple_name(pairs, out):
    # Positive: the tuple case without the underscore.
    for key, value in pairs:
        row = build(value)
        out.write(row)

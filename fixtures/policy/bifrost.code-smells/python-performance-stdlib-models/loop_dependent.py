"""Near misses: the work depends on the loop, or runs once."""

import json
from pathlib import Path


def loads(text):
    # A local helper that shares the stdlib name but does not parse.
    return text.strip()


def strip_same(rows, text):
    out = []
    for row in rows:
        out.append((row, loads(text)))
    return out


def iterable(path):
    for row in json.loads(Path(path).read_text()):
        print(row)


def file_per_path(paths, out):
    for p in paths:
        out.append(json.loads(Path(p).read_text()))
        out.append(open(p).read())


def json_lines(handle, sink):
    for line in handle:
        row = json.loads(line)
        sink.write(json.dumps(row))


def nested_iterable(rows, out):
    for row in rows:
        for item in json.loads(row):
            out.append(item)


def reassigned(parts, text):
    out = []
    for part in parts:
        text = text + part
        out.append(json.loads(text))
    return out


def formatted(items, out):
    for item in items:
        out.append(json.loads(f'{{"a": {item}}}'))


def changed_element(items, state, out):
    for item in items:
        state[item] = 1
        out.write(json.dumps(state))


def counted(items, state, out):
    for item in items:
        state["n"] += 1
        out.write(json.dumps(state))


def grown(items, out):
    seen = []
    for item in items:
        seen.append(item)
        out.write(json.dumps(seen))


def first_match(items, text):
    for item in items:
        if item:
            return json.loads(text)
    return None


def open_handle(items, handle, out):
    for item in items:
        out.append((item, handle.read(10)))


def poll(path, out):
    while not out.done:
        out.append(open(path).read())


def writes_back(items, config):
    for item in items:
        config["previous"] = json.dumps(config)


def short_list(path, out):
    for kind in [("a", 1), ("b", 2), ("c", 3), ("d", 4), ("e", 5)]:
        out.append((kind, open(path).read()))


def remote(items, client, key, out):
    for item in items:
        out.append((item, client.open(key).read()))


def options_only(items, out):
    for item in items:
        out.append((item, open(item.path, "rb").read()))


def grows_itself(items, config, out):
    for item in items:
        config.append(json.dumps(config))
    for item in items:
        out.append(json.dumps(out))


def grows_by_size(sizes, name, out):
    for size in sizes:
        out.append(open(name).read(size))


def nested_rows(text, out):
    for row in [("a,b,c,d,e", [1, [2, [3]]], "f,g,h"), ("i", "j", "k")]:
        out.append((row, json.loads(text)))


def unpacked(lines, out, body):
    for line in lines:
        seq, body = line.split(" ", 1)
        out.write(json.loads(body))
        out.write(json.dumps(body))
        out.write(open(body).read())


def unpacked_shapes(rows, out, body):
    for row in rows:
        (kind, [_, body]) = row
        out.write(json.loads(body))
    for row in rows:
        kind, *body = row
        out.write(json.dumps(body))
    for row in rows:
        out.kind, body = row
        out.write(json.loads(body))


def unpacked_in_inner_loop(lines, rows, out, body):
    for line in lines:
        out.write(json.loads(body))
        for row in rows:
            kind, body = row

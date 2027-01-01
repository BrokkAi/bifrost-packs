import json
import re


def decode_events(lines):
    events = []
    for line in lines:
        events.append(json.loads(line))
        events.append(json.loads(line, parse_float=float))
        events.append(json.dumps(line, indent=2, sort_keys=True))
        events.append(re.compile(line))
        events.append(re.compile(line, re.IGNORECASE))
    return events


def repeated_constant(rows):
    pairs = []
    for row in rows:
        pairs.append((row, json.loads('{"a": 1}')))
    return pairs


def repeated_name(rows, text):
    out = []
    for row in rows:
        out.append((row, json.loads(text)))
        out.append((row, json.loads(text, parse_float=float)))
    return out


def repeated_serialization(rows, config):
    out = []
    for row in rows:
        out.append((row, json.dumps(config, indent=2, sort_keys=True)))
    return out


def repeated_iterable(rows, text):
    # The inner iterable runs once per outer iteration.
    pairs = []
    for row in rows:
        for item in json.loads(text):
            pairs.append((row, item))
    return pairs


def repeated_read(rows, path):
    out = []
    for row in rows:
        out.append((row, open("defaults.json").read()))
        out.append((row, open(path, "rb").read()))
    return out


def repeated_long_list(path):
    out = []
    for kind in ["a", "b", "c", "d", "e", "f", "g", "h", "i"]:
        out.append((kind, open(path).read()))
    return out


def triple_quoted_constant(rows):
    out = []
    for row in rows:
        out.append((row, json.loads("""{"ok": true}""")))
    return out


def repeated_beside_unpacking(rows, text, config, path):
    for row in rows:
        seq, body = row
        print(seq, body, json.loads(text))
        print(seq, body, json.dumps(config))
        print(seq, body, open(path).read())


def repeated_unpacked_before(pair, rows):
    seq, body = pair
    for row in rows:
        print(seq, row, json.loads(body))

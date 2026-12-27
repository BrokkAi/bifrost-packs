import pickle


def repeated_parse(rows, blob):
    out = []
    for row in rows:
        out.append((row, pickle.loads(blob, encoding="latin1")))
    return out


def repeated_serialization(rows, config):
    out = []
    for row in rows:
        out.append((row, pickle.dumps(config, 4)))
    return out


def per_item(rows):
    out = []
    for row in rows:
        out.append(pickle.loads(row))
        out.append(pickle.dumps(row))
    return out

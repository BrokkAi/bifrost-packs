import fs from "node:fs";

export function repeated(rows, text, path) {
  const out = [];
  for (const row of rows) {
    out.push([row, JSON.parse('{"a": 1}')]);
    out.push([row, JSON.parse(text)]);
    out.push([row, fs.readFileSync("defaults.json", "utf8")]);
    out.push([row, fs.readFileSync(path, "utf8")]);
  }
  return out;
}

export function counted(count, text, use) {
  for (let i = 0; i < count; i++) {
    use(i, JSON.parse(text));
  }
}

export function serialized(rows, config, use) {
  for (const row of rows) {
    use(row, JSON.stringify(config));
  }
}

export function longList(text, use) {
  for (const kind of ["a", "b", "c", "d", "e", "f", "g", "h", "i"]) {
    use(kind, JSON.parse(text));
  }
}

export function returnedClosure(rows, text, use) {
  return () => {
    for (const row of rows) {
      use(row, JSON.parse(text));
    }
  };
}

export function loggedDelete(rows, config, log) {
  for (const row of rows) {
    log("delete cached item, state.count++", row, JSON.stringify(config));
  }
}

// Near misses from here on.
export function iterable(text, use) {
  for (const row of JSON.parse(text)) {
    use(row);
  }
}

export function perItem(rows, use) {
  for (const row of rows) {
    use(JSON.parse(row));
    use(JSON.stringify(row));
    use(fs.readFileSync(row, "utf8"));
    use(JSON.parse(`{"a": ${row}}`));
  }
}

export function reassigned(rows, use) {
  let text = "";
  for (const row of rows) {
    text = text + row;
    use(JSON.parse(text));
  }
}

export function changed(rows, state, use) {
  for (const row of rows) {
    state[row] = 1;
    use(JSON.stringify(state));
  }
}

export function incremented(rows, state, use) {
  for (const row of rows) {
    state.count++;
    use(row, JSON.stringify(state));
  }
}

export function grown(rows, use) {
  const seen = [];
  for (const row of rows) {
    seen.push(row);
    use(JSON.stringify(seen, null, 2));
  }
}

export function fixedList(text, use) {
  for (const kind of ["a", "b"]) {
    use(kind, JSON.parse(text));
  }
}

export function firstMatch(rows, text) {
  for (const row of rows) {
    if (row) {
      return JSON.parse(text);
    }
  }
  return null;
}

export function deferred(rows, text, later) {
  for (const row of rows) {
    later(row, () => JSON.parse(text));
  }
}

export function poll(path, use) {
  while (true) {
    use(fs.readFileSync(path, "utf8"));
  }
}

export function writesBack(rows, config, use) {
  for (const row of rows) {
    config.previous = JSON.stringify(config);
    use(row);
  }
}

export function deleted(rows, config, use) {
  for (const row of rows) {
    delete config[row];
    use(row, JSON.stringify(config));
  }
}

export function optionsOnly(items, shared, revive, use) {
  for (const item of items) {
    use(JSON.parse(item.text, revive));
    use(JSON.parse(shared, item.revive));
    use(JSON.stringify(item.text, null, "  "));
    use(fs.readFileSync(item.path, "utf8"));
  }
  for (const text of ["{}", "[]", "1", "2", "3", "4", "5", "6", "7"]) {
    use(JSON.parse(text, revive), JSON.stringify(text, null, "  "), fs.readFileSync(text, "utf8"));
    use(JSON.parse(`${text}`, revive));
  }
}

export function commasInText(text, use) {
  for (const kind of ["a,b,c,d,e,f,g,h,i"]) {
    use(kind, JSON.parse(text));
  }
}

// Reported again: an escaped quote does not end the constant.
export function escaped(rows, use) {
  for (const row of rows) {
    use(row, JSON.parse("{\"ok\":true}"));
  }
}

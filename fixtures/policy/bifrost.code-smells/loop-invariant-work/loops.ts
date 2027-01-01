import fs from "node:fs";

export function repeated(rows: string[], text: string, path: string) {
  const out: unknown[] = [];
  for (const row of rows) {
    out.push([row, JSON.parse('{"a": 1}')]);
    out.push([row, JSON.parse(text)]);
    out.push([row, fs.readFileSync("defaults.json", "utf8")]);
    out.push([row, fs.readFileSync(path, "utf8")]);
  }
  return out;
}

export function counted(count: number, text: string, use: (...values: unknown[]) => void) {
  for (let i = 0; i < count; i++) {
    use(i, JSON.parse(text));
  }
}

export function serialized(rows: string[], config: object, use: (...values: unknown[]) => void) {
  for (const row of rows) {
    use(row, JSON.stringify(config));
  }
}

export function longList(text: string, use: (...values: unknown[]) => void) {
  for (const kind of ["a", "b", "c", "d", "e", "f", "g", "h", "i"]) {
    use(kind, JSON.parse(text));
  }
}

export function returnedClosure(rows: string[], text: string, use: (...values: unknown[]) => void) {
  return () => {
    for (const row of rows) {
      use(row, JSON.parse(text));
    }
  };
}

export function loggedDelete(rows: string[], config: object, log: (...values: unknown[]) => void) {
  for (const row of rows) {
    log("delete cached item, state.count++", row, JSON.stringify(config));
  }
}

// Near misses from here on.
export function iterable(text: string, use: (...values: unknown[]) => void) {
  for (const row of JSON.parse(text)) {
    use(row);
  }
}

export function perItem(rows: string[], use: (...values: unknown[]) => void) {
  for (const row of rows) {
    use(JSON.parse(row));
    use(JSON.stringify(row));
    use(fs.readFileSync(row, "utf8"));
    use(JSON.parse(`{"a": ${row}}`));
  }
}

export function reassigned(rows: string[], use: (...values: unknown[]) => void) {
  let text = "";
  for (const row of rows) {
    text = text + row;
    use(JSON.parse(text));
  }
}

export function changed(rows: string[], state: Record<string, number>, use: (...values: unknown[]) => void) {
  for (const row of rows) {
    state[row] = 1;
    use(JSON.stringify(state));
  }
}

export function incremented(rows: string[], state: Record<string, number>, use: (...values: unknown[]) => void) {
  for (const row of rows) {
    state.count++;
    use(row, JSON.stringify(state));
  }
}

export function grown(rows: string[], use: (...values: unknown[]) => void) {
  const seen: string[] = [];
  for (const row of rows) {
    seen.push(row);
    use(JSON.stringify(seen, null, 2));
  }
}

export function fixedList(text: string, use: (...values: unknown[]) => void) {
  for (const kind of ["a", "b"]) {
    use(kind, JSON.parse(text));
  }
}

export function firstMatch(rows: string[], text: string) {
  for (const row of rows) {
    if (row) {
      return JSON.parse(text);
    }
  }
  return null;
}

export function deferred(rows: string[], text: string, later: (row: string, run: () => unknown) => void) {
  for (const row of rows) {
    later(row, () => JSON.parse(text));
  }
}

export function poll(path: string, use: (...values: unknown[]) => void) {
  while (true) {
    use(fs.readFileSync(path, "utf8"));
  }
}

export function writesBack(rows: string[], config: Record<string, string>, use: (...values: unknown[]) => void) {
  for (const row of rows) {
    config.previous = JSON.stringify(config);
    use(row);
  }
}

export function deleted(rows: string[], config: Record<string, string>, use: (...values: unknown[]) => void) {
  for (const row of rows) {
    delete config[row];
    use(row, JSON.stringify(config));
  }
}

export function optionsOnly(items: { text: string; path: string; revive: () => unknown }[], shared: string, revive: () => unknown, use: (...values: unknown[]) => void) {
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

export function commasInText(text: string, use: (...values: unknown[]) => void) {
  for (const kind of ["a,b,c,d,e,f,g,h,i"]) {
    use(kind, JSON.parse(text));
  }
}

// Reported again: an escaped quote does not end the constant.
export function escaped(rows: string[], use: (...values: unknown[]) => void) {
  for (const row of rows) {
    use(row, JSON.parse("{\"ok\":true}"));
  }
}

// Near misses: the loop assigns the input by destructuring.
export function destructured(rows: any[], use: (...values: unknown[]) => void) {
  let kind: any, body: any;
  for (const row of rows) {
    [kind, body] = row;
    use(kind, JSON.parse(body));
    use(kind, fs.readFileSync(body, "utf8"));
  }
  for (const row of rows) {
    ({ kind, text: body = "1" } = row);
    use(kind, JSON.parse(body));
    use(kind, JSON.stringify(body));
  }
}

// Reported: the loop destructures other names.
export function besideDestructuring(rows: any[], text: string, config: object, path: string, use: (...values: unknown[]) => void) {
  for (const row of rows) {
    const { kind, body } = row;
    use(kind, body, JSON.parse(text));
    use(kind, body, JSON.stringify(config));
    use(kind, body, fs.readFileSync(path, "utf8"));
  }
}

// Reported: the loop's target is an existing variable, and the input another name.
export function besideExistingTarget(rows: any[], text: string, use: (...values: unknown[]) => void) {
  let row: any;
  for (row of rows) {
    use(row, JSON.parse(text));
  }
}

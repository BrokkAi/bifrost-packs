import java.io.BufferedReader;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;

class Loops {
  private Parser parser;
  private Mapper mapper;

  void repeated(List<String> rows, String text, Path path, Object config) throws IOException {
    for (String row : rows) {
      use(row, parser.parse("{}"));
      use(row, parser.parse(text));
      use(row, mapper.writeValueAsString(config));
      use(row, Files.readString(Path.of("defaults.json")));
      use(row, Files.readAllBytes(Paths.get(text)));
      use(row, Files.readString(path));
    }
  }

  void counted(int count, String text) {
    for (int i = 0; i < count; i++) {
      use(i, parser.parse(text));
    }
  }

  // Near misses from here on.
  void iterable(String text) {
    for (Object row : parser.parse(text)) {
      use(row, row);
    }
  }

  void perItem(List<String> rows) throws IOException {
    for (String row : rows) {
      String trimmed = row.trim();
      use(row, parser.parse(trimmed));
      use(row, mapper.writeValueAsString(row));
      use(row, Files.readString(Path.of(row)));
    }
  }

  void decoded(List<java.nio.charset.Charset> charsets, String name, Path path) throws IOException {
    for (java.nio.charset.Charset charset : charsets) {
      use(charset, Files.readString(Path.of(name), charset));
      use(charset, Files.readString(path, charset));
      use(charset, Files.readString(Path.of(name), java.nio.charset.Charset.forName(charset.name())));
    }
  }

  void joined(List<String> rows, String base) throws IOException {
    for (String row : rows) {
      use(row, Files.readString(Path.of(base, row)));
    }
  }

  void lines(BufferedReader reader) throws IOException {
    String line;
    while ((line = reader.readLine()) != null) {
      use(line, parser.parse(line));
    }
  }

  void grown(List<String> rows) {
    List<String> seen = new ArrayList<>();
    for (String row : rows) {
      seen.add(row);
      use(row, mapper.writeValueAsString(seen));
    }
  }

  Object firstMatch(List<String> rows, String text) {
    for (String row : rows) {
      if (row.isEmpty()) {
        return parser.parse(text);
      }
    }
    return null;
  }

  void poll(Path path) throws IOException {
    while (true) {
      use(path, Files.readString(path));
    }
  }

  void use(Object left, Object right) {}
}

interface Parser {
  List<Object> parse(String text);
}

interface Mapper {
  String writeValueAsString(Object value);
}

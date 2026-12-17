package demo.util;

import java.io.IOException;

public final class Exec {
    private Exec() {
    }

    public static Process execSimple(String command) throws IOException {
        return Runtime.getRuntime().exec(command);
    }
}

package demo;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public class Job {
    private final List<String> args = new ArrayList<>();

    public Job command(String... parts) {
        args.addAll(Arrays.asList(parts));
        return this;
    }
}

package demo;

import java.util.HashMap;
import java.util.Map;

public class Registry {
    private final Map<String, Object> entries = new HashMap<>();

    public Object lookup(String name) {
        return entries.get(name);
    }
}

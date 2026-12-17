package demo;

public class StateReader {
    private final String text;

    public StateReader(String text) {
        this.text = text;
    }

    public Object readObject() {
        return text.length();
    }
}

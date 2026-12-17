package app;

/** Only transforms its argument, also when the text is a URL. */
final class Names {
    String clean(String url) {
        return url.trim();
    }
}

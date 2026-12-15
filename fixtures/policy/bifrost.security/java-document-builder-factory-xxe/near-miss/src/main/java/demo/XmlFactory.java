package demo;

import java.io.InputStream;
import org.w3c.dom.Document;

/** A workspace factory with the JDK's method names; it parses nothing. */
public final class XmlFactory {
    public static XmlFactory newInstance() {
        return new XmlFactory();
    }

    public XmlFactory newDocumentBuilder() {
        return this;
    }

    public Document parse(InputStream in) {
        return null;
    }
}

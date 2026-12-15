package demo;

import java.io.InputStream;
import javax.xml.parsers.DocumentBuilder;
import javax.xml.parsers.DocumentBuilderFactory;
import org.w3c.dom.Document;

public class FormReader {
    public Document dynamicForm(InputStream xfa) throws Exception {
        return DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(xfa);
    }

    public DocumentBuilder defaultBuilder() throws Exception {
        return DocumentBuilderFactory.newDefaultInstance().newDocumentBuilder();
    }

    public Document namespaced(InputStream in) throws Exception {
        DocumentBuilder builder = DocumentBuilderFactory.newNSInstance().newDocumentBuilder();
        builder.setErrorHandler(null);
        return builder.parse(in);
    }

    public Document defaultNamespaced(InputStream in) throws Exception {
        return DocumentBuilderFactory.newDefaultNSInstance().newDocumentBuilder().parse(in, "urn:forms");
    }

    public Document factoryInLocal(InputStream in) throws Exception {
        DocumentBuilderFactory factory = DocumentBuilderFactory.newInstance();
        DocumentBuilder builder = factory.newDocumentBuilder();
        return builder.parse(in);
    }
}

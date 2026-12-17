package demo;

import java.io.ByteArrayInputStream;
import java.io.InputStream;

public class Upload {
    private final byte[] data;

    public Upload(byte[] data) {
        this.data = data.clone();
    }

    public InputStream getInputStream() {
        return new ByteArrayInputStream(data);
    }
}

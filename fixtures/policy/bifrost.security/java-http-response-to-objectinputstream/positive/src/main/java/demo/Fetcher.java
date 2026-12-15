package demo;

import java.io.InputStream;
import java.io.ObjectInputStream;
import java.net.URL;

public class Fetcher {
    public Object fetch(URL url) throws Exception {
        return decode(url.openConnection().getInputStream());
    }

    private static Object decode(InputStream body) throws Exception {
        ObjectInputStream ois = new ObjectInputStream(body);
        return ois.readObject();
    }
}

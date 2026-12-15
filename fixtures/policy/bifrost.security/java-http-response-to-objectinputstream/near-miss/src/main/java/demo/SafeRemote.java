package demo;

import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.io.ObjectInputFilter;
import java.io.ObjectInputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;

public class SafeRemote {
    public Object filtered(URL url) throws Exception {
        HttpURLConnection conn = (HttpURLConnection) url.openConnection();
        ObjectInputStream ois = new ObjectInputStream(conn.getInputStream());
        ois.setObjectInputFilter(ObjectInputFilter.Config.createFilter("demo.*;!*"));
        return ois.readObject();
    }

    public String json(HttpClient client, HttpRequest request) throws Exception {
        HttpResponse<InputStream> response = client.send(request, HttpResponse.BodyHandlers.ofInputStream());
        byte[] body = response.body().readAllBytes();
        return new String(body, StandardCharsets.UTF_8);
    }

    public Object resourceStream() throws Exception {
        ObjectInputStream ois = new ObjectInputStream(SafeRemote.class.getResourceAsStream("/state.ser"));
        return ois.readObject();
    }

    public Object resourceUrl() throws Exception {
        URL resource = SafeRemote.class.getResource("/state.ser");
        ObjectInputStream ois = new ObjectInputStream(resource.openStream());
        return ois.readObject();
    }

    public Object constant() throws Exception {
        byte[] raw = {(byte) 0xac, (byte) 0xed, 0x00, 0x05, 0x70};
        ObjectInputStream ois = new ObjectInputStream(new ByteArrayInputStream(raw));
        return ois.readObject();
    }

    public Object ownUpload(Upload upload) throws Exception {
        ObjectInputStream ois = new ObjectInputStream(upload.getInputStream());
        return ois.readObject();
    }
}

package demo;

import java.io.BufferedInputStream;
import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.io.ObjectInputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLConnection;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

public class Remote {
    public Object error(URL url) throws Exception {
        HttpURLConnection conn = (HttpURLConnection) url.openConnection();
        InputStream in = conn.getErrorStream();
        ObjectInputStream ois = new ObjectInputStream(in);
        return ois.readObject();
    }

    public Object http(URL url) throws Exception {
        HttpURLConnection conn = (HttpURLConnection) url.openConnection();
        ObjectInputStream ois = new ObjectInputStream(new BufferedInputStream(conn.getInputStream()));
        return ois.readObject();
    }

    public Object plain(URL url) throws Exception {
        URLConnection conn = url.openConnection();
        ObjectInputStream ois = new ObjectInputStream(conn.getInputStream());
        return ois.readUnshared();
    }

    public Object client(HttpClient client, HttpRequest request) throws Exception {
        HttpResponse<InputStream> response = client.send(request, HttpResponse.BodyHandlers.ofInputStream());
        ObjectInputStream ois = new ObjectInputStream(response.body());
        return ois.readObject();
    }

    public Object bytes(HttpClient client, HttpRequest request) throws Exception {
        HttpResponse<byte[]> response = client.send(request, HttpResponse.BodyHandlers.ofByteArray());
        byte[] body = response.body();
        ObjectInputStream ois = new ObjectInputStream(new ByteArrayInputStream(body));
        return ois.readObject();
    }

    public Object readAll(URL url) throws Exception {
        HttpURLConnection conn = (HttpURLConnection) url.openConnection();
        byte[] body = conn.getInputStream().readAllBytes();
        ObjectInputStream ois = new ObjectInputStream(new ByteArrayInputStream(body));
        return ois.readObject();
    }
}

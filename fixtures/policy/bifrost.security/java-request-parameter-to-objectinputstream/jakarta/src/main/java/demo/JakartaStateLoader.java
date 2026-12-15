package demo;

import jakarta.servlet.http.HttpServletRequest;
import java.io.ByteArrayInputStream;
import java.io.ObjectInputStream;
import java.util.Base64;

public class JakartaStateLoader {
    public Object load(HttpServletRequest request) throws Exception {
        byte[] raw = Base64.getDecoder().decode(request.getParameter("state"));
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        return in.readObject();
    }
}

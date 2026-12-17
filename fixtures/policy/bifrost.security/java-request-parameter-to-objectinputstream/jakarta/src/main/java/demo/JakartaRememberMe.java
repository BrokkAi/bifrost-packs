package demo;

import jakarta.servlet.http.Cookie;
import jakarta.servlet.http.HttpServletRequest;
import java.io.ByteArrayInputStream;
import java.io.ObjectInputStream;
import java.util.Base64;

public class JakartaRememberMe {
    public Object load(HttpServletRequest request) throws Exception {
        Cookie cookie = request.getCookies()[0];
        String value = cookie.getValue();
        byte[] raw = Base64.getDecoder().decode(value);
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        return in.readObject();
    }
}

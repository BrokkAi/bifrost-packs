package demo;

import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.io.ObjectInputStream;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import javax.servlet.http.Cookie;
import javax.servlet.http.HttpServletRequest;
import org.springframework.web.bind.annotation.CookieValue;
import org.springframework.web.bind.annotation.GetMapping;

public class RememberMe {
    public Object decoded(HttpServletRequest request) throws Exception {
        Cookie cookie = find(request, "rememberMe");
        String value = cookie.getValue();
        byte[] bytes = Base64.getDecoder().decode(value);
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(bytes));
        return in.readObject();
    }

    public Object wrapped(HttpServletRequest request) throws Exception {
        Cookie cookie = find(request, "user");
        InputStream raw = new ByteArrayInputStream(cookie.getValue().getBytes(StandardCharsets.UTF_8));
        InputStream decoded = Base64.getDecoder().wrap(raw);
        ObjectInputStream in = new ObjectInputStream(decoded);
        return in.readObject();
    }

    @GetMapping("/session")
    public Object fromAnnotation(@CookieValue("session") String session) throws Exception {
        byte[] bytes = Base64.getDecoder().decode(session);
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(bytes));
        return in.readObject();
    }

    private static Cookie find(HttpServletRequest request, String name) {
        Cookie[] cookies = request.getCookies();
        if (cookies != null) {
            for (Cookie cookie : cookies) {
                if (name.equals(cookie.getName())) {
                    return cookie;
                }
            }
        }
        return new Cookie(name, "");
    }
}

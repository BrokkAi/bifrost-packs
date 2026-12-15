package demo;

import java.io.ByteArrayInputStream;
import java.io.ObjectInputFilter;
import java.io.ObjectInputStream;
import java.util.Base64;
import javax.servlet.http.Cookie;
import javax.servlet.http.HttpServletRequest;
import org.springframework.web.bind.annotation.CookieValue;

public class CookieChecks {
    private static final byte[] STORED = new byte[0];

    public Object compared(HttpServletRequest request) throws Exception {
        Cookie cookie = request.getCookies()[0];
        if (!"expected".equals(cookie.getValue())) {
            return null;
        }
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(STORED));
        return in.readObject();
    }

    public Object filtered(HttpServletRequest request) throws Exception {
        Cookie cookie = request.getCookies()[0];
        byte[] bytes = Base64.getDecoder().decode(cookie.getValue());
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(bytes));
        in.setObjectInputFilter(ObjectInputFilter.Config.createFilter("demo.*;!*"));
        return in.readObject();
    }

    public Object notAHandler(@CookieValue("session") String session) throws Exception {
        byte[] bytes = Base64.getDecoder().decode(session);
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(bytes));
        return in.readObject();
    }
}

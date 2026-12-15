package demo;

import javax.naming.Context;
import javax.servlet.http.Cookie;
import javax.servlet.http.HttpServletRequest;
import org.springframework.web.bind.annotation.CookieValue;
import org.springframework.web.bind.annotation.GetMapping;

public class CookieLocator {
    private final Context context;

    public CookieLocator(Context context) {
        this.context = context;
    }

    public Object fromCookie(HttpServletRequest request) throws Exception {
        Cookie cookie = request.getCookies()[0];
        String name = cookie.getValue();
        return context.lookup(name);
    }

    @GetMapping("/resource")
    public Object fromAnnotation(@CookieValue("resource") String name) throws Exception {
        return context.lookup(name);
    }
}

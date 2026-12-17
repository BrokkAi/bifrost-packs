package demo;

import jakarta.servlet.http.HttpServletRequest;
import java.io.IOException;

public class JakartaCommandHandler {
    public void lookup(HttpServletRequest request) throws IOException {
        String target = request.getParameter("target");
        Runtime.getRuntime().exec("nslookup " + target);
    }

    public void finger(HttpServletRequest request) throws IOException {
        String[] names = request.getParameterValues("name");
        String first = names[0];
        Runtime.getRuntime().exec("finger " + first);
    }
}

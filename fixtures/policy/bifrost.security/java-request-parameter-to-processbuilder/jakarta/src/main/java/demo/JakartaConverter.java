package demo;

import jakarta.servlet.http.HttpServletRequest;

public class JakartaConverter {
    public Process flag(HttpServletRequest request) throws Exception {
        String flag = request.getParameter("flag");
        ProcessBuilder builder = new ProcessBuilder("docling", flag);
        return builder.start();
    }
}

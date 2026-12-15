package demo;

import javax.servlet.http.Cookie;
import javax.servlet.http.HttpServletRequest;

public class Converter {
    public Process flag(HttpServletRequest request) throws Exception {
        String flag = request.getParameter("flag");
        ProcessBuilder builder = new ProcessBuilder("docling", flag);
        return builder.start();
    }

    public Process lastOfFour(HttpServletRequest request) throws Exception {
        String path = request.getParameter("path");
        ProcessBuilder builder = new ProcessBuilder("docling", "--to", "md", path);
        return builder.start();
    }

    public Process shell(HttpServletRequest request) throws Exception {
        String size = request.getParameter("size");
        ProcessBuilder builder = new ProcessBuilder("/bin/sh", "-c", "convert in.png -resize " + size + "% out.png");
        return builder.start();
    }

    public Process command(HttpServletRequest request) throws Exception {
        String flag = request.getParameter("flag");
        ProcessBuilder builder = new ProcessBuilder();
        builder.command("docling", flag);
        return builder.start();
    }

    public Process array(HttpServletRequest request) throws Exception {
        String[] argv = {"docling", request.getParameter("flag")};
        return new ProcessBuilder(argv).start();
    }

    public Process values(HttpServletRequest request) throws Exception {
        String[] flags = request.getParameterValues("flag");
        String first = flags[0];
        return new ProcessBuilder("docling", first).start();
    }

    public Process cookie(HttpServletRequest request) throws Exception {
        Cookie cookie = request.getCookies()[0];
        String profile = cookie.getValue();
        return new ProcessBuilder("docling", "--profile", profile).start();
    }
}

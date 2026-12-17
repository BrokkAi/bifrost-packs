package demo.web;

import demo.util.Exec;
import java.io.IOException;
import javax.servlet.http.HttpServletRequest;

public class CommandController {
    public void ping(HttpServletRequest request) throws IOException {
        String host = request.getParameter("host");
        Runtime.getRuntime().exec("ping -c 1 " + host);
    }

    public void help(HttpServletRequest request) throws IOException {
        String file = request.getParameter("file");
        Exec.execSimple("cat /var/help/" + file);
    }

    public void helpFile(HttpServletRequest request) throws IOException {
        String helpFile = new ParameterParser(request).getRawParameter("HelpFile");
        String command = "cmd.exe /c type \"" + helpFile + "\"";
        Exec.execSimple(command);
    }

    public void list(HttpServletRequest request) throws IOException {
        String dir = defuse(request.getParameter("dir"));
        Runtime.getRuntime().exec("ls " + dir);
    }

    public void finger(HttpServletRequest request) throws IOException {
        String[] names = request.getParameterValues("name");
        String first = names[0];
        Runtime.getRuntime().exec("finger " + first);
    }

    private static String defuse(String value) {
        return value.trim();
    }
}

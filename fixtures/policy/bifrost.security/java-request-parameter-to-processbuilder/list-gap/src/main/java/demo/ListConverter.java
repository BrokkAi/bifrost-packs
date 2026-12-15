package demo;

import java.util.ArrayList;
import java.util.List;
import javax.servlet.http.HttpServletRequest;

public class ListConverter {
    public Process list(HttpServletRequest request) throws Exception {
        List<String> args = new ArrayList<>();
        args.add("docling");
        args.add(request.getParameter("flag"));
        return new ProcessBuilder(args).start();
    }

    public Process commandList(HttpServletRequest request) throws Exception {
        List<String> args = new ArrayList<>();
        args.add(request.getParameter("flag"));
        ProcessBuilder builder = new ProcessBuilder();
        builder.command(args);
        return builder.start();
    }

    public Process single(HttpServletRequest request) throws Exception {
        String program = request.getParameter("program");
        ProcessBuilder builder = new ProcessBuilder(program);
        return builder.start();
    }
}

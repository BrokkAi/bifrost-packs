package demo;

import java.io.IOException;
import javax.servlet.http.HttpServletRequest;

public class SafeCommands {
    void constantCommand(HttpServletRequest request) throws IOException {
        String host = request.getParameter("host");
        if (host.isEmpty()) {
            return;
        }
        Runtime.getRuntime().exec("uptime");
    }

    void argvArray(HttpServletRequest request) throws IOException {
        String host = request.getParameter("host");
        Runtime.getRuntime().exec(new String[] {"ping", "-c", "1", host});
    }

    void sameNamedExec(HttpServletRequest request) {
        String query = request.getParameter("q");
        new QueryRunner().exec(query);
    }

    static final class QueryRunner {
        int exec(String query) {
            return query.length();
        }
    }
}

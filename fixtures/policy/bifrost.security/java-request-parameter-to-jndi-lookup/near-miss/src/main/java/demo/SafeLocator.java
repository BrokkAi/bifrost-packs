package demo;

import java.util.Map;
import javax.naming.Context;
import javax.naming.InitialContext;
import javax.servlet.http.HttpServletRequest;
import org.springframework.web.bind.annotation.RequestParam;

public class SafeLocator {
    private static final Map<String, String> QUEUES = Map.of("orders", "java:comp/env/jms/Orders");

    public Object constant(HttpServletRequest request, Context context) throws Exception {
        if (request.getParameter("queue") == null) {
            return null;
        }
        return context.lookup("java:comp/env/jms/Queue");
    }

    public Object constantNew(HttpServletRequest request) throws Exception {
        if (request.getParameter("queue") == null) {
            return null;
        }
        return new InitialContext().lookup("java:comp/env/jms/Queue");
    }

    public Object allowList(HttpServletRequest request, Context context) throws Exception {
        String name = QUEUES.get(request.getParameter("queue"));
        if (name == null) {
            throw new IllegalArgumentException("unknown queue");
        }
        return context.lookup(name);
    }

    public Object notAHandler(@RequestParam String name, Context context) throws Exception {
        return context.lookup(name);
    }

    public Object ownRegistry(HttpServletRequest request, Registry registry) {
        return registry.lookup(request.getParameter("queue"));
    }
}

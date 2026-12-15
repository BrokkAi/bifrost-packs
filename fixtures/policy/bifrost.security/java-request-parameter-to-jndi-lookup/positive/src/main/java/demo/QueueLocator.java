package demo;

import javax.naming.Context;
import javax.naming.InitialContext;
import javax.naming.directory.InitialDirContext;
import javax.servlet.http.HttpServletRequest;

public class QueueLocator {
    public Object fromContext(HttpServletRequest request, Context context) throws Exception {
        String name = request.getParameter("queue");
        return context.lookup(name);
    }

    public Object fromLocal(HttpServletRequest request) throws Exception {
        String name = request.getParameter("queue");
        InitialContext context = new InitialContext();
        return context.lookup(name);
    }

    public Object fromNew(HttpServletRequest request) throws Exception {
        String name = request.getParameter("queue");
        return new InitialContext().lookup(name);
    }

    public Object fromDirectory(HttpServletRequest request) throws Exception {
        String name = request.getParameter("queue");
        return new InitialDirContext().lookup(name);
    }

    public Object fromValues(HttpServletRequest request, Context context) throws Exception {
        String[] names = request.getParameterValues("queue");
        String name = names[0];
        return context.lookup("java:comp/env/" + name);
    }

    public Object fromBuilder(HttpServletRequest request, Context context) throws Exception {
        StringBuilder name = new StringBuilder("java:comp/env/jms/");
        name.append(request.getParameter("queue"));
        return context.lookup(name.toString());
    }

    public Object fromFormat(HttpServletRequest request, Context context) throws Exception {
        String queue = request.getParameter("queue");
        String name = String.format("java:comp/env/jms/%s", queue);
        return context.lookup(name);
    }
}

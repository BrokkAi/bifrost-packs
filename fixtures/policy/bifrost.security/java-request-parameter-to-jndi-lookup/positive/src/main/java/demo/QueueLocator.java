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
}

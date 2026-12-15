package demo;

import java.io.IOException;
import javax.naming.NamingException;
import javax.naming.directory.DirContext;
import javax.naming.directory.SearchControls;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;

public class LoginServlet extends HttpServlet {
    private DirContext directory;

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response) throws IOException {
        String uid = request.getParameter("uid");
        try {
            boolean found = directory.search("ou=people", "(uid=" + uid + ")", new SearchControls()).hasMore();
            response.setStatus(found ? 200 : 401);
        } catch (NamingException e) {
            throw new IOException(e);
        }
    }
}

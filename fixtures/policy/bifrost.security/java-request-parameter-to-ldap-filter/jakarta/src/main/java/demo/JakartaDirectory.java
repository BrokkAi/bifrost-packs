package demo;

import jakarta.servlet.http.HttpServletRequest;
import javax.naming.NamingException;
import javax.naming.directory.DirContext;
import javax.naming.directory.SearchControls;

public class JakartaDirectory {
    public boolean exists(DirContext directory, HttpServletRequest request) throws NamingException {
        String uid = request.getParameter("uid");
        return directory.search("ou=people", "(uid=" + uid + ")", new SearchControls()).hasMore();
    }
}

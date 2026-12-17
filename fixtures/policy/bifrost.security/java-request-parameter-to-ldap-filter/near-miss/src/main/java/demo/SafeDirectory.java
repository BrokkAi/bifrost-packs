package demo;

import javax.naming.NamingException;
import javax.naming.directory.Attributes;
import javax.naming.directory.BasicAttribute;
import javax.naming.directory.BasicAttributes;
import javax.naming.directory.DirContext;
import javax.naming.directory.SearchControls;
import javax.servlet.http.HttpServletRequest;
import org.springframework.web.bind.annotation.RequestParam;

public class SafeDirectory {
    private final DirContext directory;

    public SafeDirectory(DirContext directory) {
        this.directory = directory;
    }

    public boolean filterArgs(HttpServletRequest request) throws NamingException {
        String uid = request.getParameter("uid");
        return directory.search("ou=people", "(uid={0})", new Object[] {uid}, new SearchControls()).hasMore();
    }

    public boolean constant(HttpServletRequest request) throws NamingException {
        System.out.println(request.getParameter("uid"));
        return directory.search("ou=people", "(uid=admin)", new SearchControls()).hasMore();
    }

    public boolean attributes(HttpServletRequest request) throws NamingException {
        Attributes match = new BasicAttributes(true);
        match.put(new BasicAttribute("uid", request.getParameter("uid")));
        return directory.search("ou=people", match).hasMore();
    }

    public boolean baseOnly(HttpServletRequest request) throws NamingException {
        String base = "ou=" + request.getParameter("unit");
        return directory.search(base, "(objectClass=person)", new SearchControls()).hasMore();
    }

    public boolean escaped(HttpServletRequest request) throws NamingException {
        String uid = escape(request.getParameter("uid"));
        return directory.search("ou=people", "(uid=" + uid + ")", new SearchControls()).hasMore();
    }

    static String escape(String value) {
        StringBuilder out = new StringBuilder();
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            switch (c) {
                case '\\': out.append("\\5c"); break;
                case '*': out.append("\\2a"); break;
                case '(': out.append("\\28"); break;
                case ')': out.append("\\29"); break;
                case '\0': out.append("\\00"); break;
                default: out.append(c);
            }
        }
        return out.toString();
    }

    public boolean notHandler(@RequestParam("uid") String uid) throws NamingException {
        return directory.search("ou=people", "(uid=" + uid + ")", new SearchControls()).hasMore();
    }

    public boolean lookalike(HttpServletRequest request) {
        return new LocalDirectory().search("ou=people", "(uid=" + request.getParameter("uid") + ")", new SearchControls());
    }

    static final class LocalDirectory {
        boolean search(String name, String filter, SearchControls controls) {
            return false;
        }
    }
}

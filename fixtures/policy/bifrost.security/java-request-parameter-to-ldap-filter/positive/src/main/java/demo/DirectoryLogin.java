package demo;

import java.util.Hashtable;
import javax.naming.Context;
import javax.naming.Name;
import javax.naming.NamingEnumeration;
import javax.naming.NamingException;
import javax.naming.directory.DirContext;
import javax.naming.directory.InitialDirContext;
import javax.naming.directory.SearchControls;
import javax.naming.directory.SearchResult;
import javax.servlet.http.HttpServletRequest;

public class DirectoryLogin {
    private final DirContext directory;

    public DirectoryLogin(DirContext directory) {
        this.directory = directory;
    }

    public boolean login(HttpServletRequest request) throws NamingException {
        String uid = request.getParameter("uid");
        String filter = "(&(objectClass=person)(uid=" + uid + "))";
        NamingEnumeration<SearchResult> hits = directory.search("ou=people", filter, new SearchControls());
        return hits.hasMore();
    }

    public boolean direct(HttpServletRequest request) throws NamingException {
        Hashtable<String, String> env = new Hashtable<>();
        env.put(Context.INITIAL_CONTEXT_FACTORY, "com.sun.jndi.ldap.LdapCtxFactory");
        env.put(Context.PROVIDER_URL, "ldap://127.0.0.1:389");
        InitialDirContext context = new InitialDirContext(env);
        return context.search("ou=people", "(uid=" + request.getParameter("uid") + ")", new SearchControls()).hasMore();
    }

    public boolean alias(HttpServletRequest request) throws NamingException {
        String mail = request.getParameter("mail");
        return search("(mail=" + mail + ")").hasMore();
    }

    private NamingEnumeration<SearchResult> search(String filter) throws NamingException {
        return directory.search("ou=people", filter, new SearchControls());
    }

    public boolean expression(HttpServletRequest request) throws NamingException {
        String group = request.getParameter("group");
        String expr = "(&(memberOf=" + group + ")(uid={0}))";
        return directory.search("ou=people", expr, new Object[] {"alice"}, new SearchControls()).hasMore();
    }

    public boolean byName(Name base, HttpServletRequest request) throws NamingException {
        StringBuilder filter = new StringBuilder("(cn=");
        filter.append(request.getParameter("cn")).append(")");
        return directory.search(base, filter.toString(), new SearchControls()).hasMore();
    }

    public boolean formatted(HttpServletRequest request) throws NamingException {
        String filter = String.format("(sn=%s)", request.getParameter("sn"));
        return directory.search("ou=people", filter, new SearchControls()).hasMore();
    }

    public boolean formattedTwice(HttpServletRequest request) throws NamingException {
        String filter = String.format("(&(uid=%s)(o=%s))", "alice", request.getParameter("org"));
        return directory.search("ou=people", filter, new SearchControls()).hasMore();
    }

    public boolean anyOf(HttpServletRequest request) throws NamingException {
        String[] uids = request.getParameterValues("uid");
        String first = uids[0];
        return directory.search("ou=people", "(uid=" + first + ")", new SearchControls()).hasMore();
    }
}

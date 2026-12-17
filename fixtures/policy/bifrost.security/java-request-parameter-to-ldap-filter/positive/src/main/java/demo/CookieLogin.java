package demo;

import javax.naming.NamingEnumeration;
import javax.naming.NamingException;
import javax.naming.directory.DirContext;
import javax.naming.directory.SearchControls;
import javax.naming.directory.SearchResult;
import javax.servlet.http.Cookie;
import javax.servlet.http.HttpServletRequest;

public class CookieLogin {
    private final DirContext directory;

    public CookieLogin(DirContext directory) {
        this.directory = directory;
    }

    public boolean remembered(HttpServletRequest request) throws NamingException {
        Cookie cookie = request.getCookies()[0];
        String user = cookie.getValue();
        String filter = "(uid=" + user + ")";
        NamingEnumeration<SearchResult> hits = directory.search("ou=people", filter, new SearchControls());
        return hits.hasMore();
    }
}

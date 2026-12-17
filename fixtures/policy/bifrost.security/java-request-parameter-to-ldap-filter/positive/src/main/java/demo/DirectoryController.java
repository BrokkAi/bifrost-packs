package demo;

import javax.naming.NamingException;
import javax.naming.ldap.LdapContext;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

public class DirectoryController {
    private final LdapContext ldap;

    public DirectoryController(LdapContext ldap) {
        this.ldap = ldap;
    }

    @GetMapping("/users")
    public boolean exists(@RequestParam("uid") String uid) throws NamingException {
        return ldap.search("ou=people", "(uid=" + uid + ")", null).hasMore();
    }
}

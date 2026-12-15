package demo;

import javax.naming.Context;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

public class EndpointController {
    private final Context context;

    public EndpointController(Context context) {
        this.context = context;
    }

    @GetMapping("/endpoint")
    public String endpoint(@RequestParam("jndi") String jndiName) throws Exception {
        return String.valueOf(resolve(jndiName));
    }

    private Object resolve(String jndiName) throws Exception {
        return context.lookup(jndiName);
    }
}

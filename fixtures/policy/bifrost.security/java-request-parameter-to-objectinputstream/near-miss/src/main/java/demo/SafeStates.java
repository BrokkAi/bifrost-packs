package demo;

import java.io.ByteArrayInputStream;
import java.io.ObjectInputFilter;
import java.io.ObjectInputStream;
import java.util.Base64;
import java.util.Map;
import javax.servlet.http.HttpServletRequest;
import org.springframework.web.bind.annotation.RequestParam;

public class SafeStates {
    private final Object initial;

    public SafeStates(HttpServletRequest request) throws Exception {
        byte[] raw = Base64.getDecoder().decode(request.getParameter("state"));
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        in.setObjectInputFilter(ObjectInputFilter.Config.createFilter("demo.*;!*"));
        initial = in.readObject();
    }

    public Object filtered(HttpServletRequest request) throws Exception {
        byte[] raw = Base64.getDecoder().decode(request.getParameter("state"));
        try (ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw))) {
            in.setObjectInputFilter(ObjectInputFilter.Config.createFilter("demo.*;!*"));
            return in.readObject();
        }
    }

    public Object constant(HttpServletRequest request) throws Exception {
        if (request.getParameter("reset") == null) {
            return initial;
        }
        byte[] raw = Base64.getDecoder().decode("rO0ABXA=");
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        return in.readObject();
    }

    public Object resource() throws Exception {
        ObjectInputStream in = new ObjectInputStream(SafeStates.class.getResourceAsStream("/state.ser"));
        return in.readObject();
    }

    public Object notAHandler(@RequestParam String state) throws Exception {
        byte[] raw = Base64.getDecoder().decode(state);
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        return in.readObject();
    }

    public Object mapReplace(HttpServletRequest request, Map<String, String> states) throws Exception {
        states.containsKey(request.getParameter("state"));
        String state = states.replace("current", "rO0ABXA=").replace('-', '+');
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(Base64.getDecoder().decode(state)));
        return in.readObject();
    }

    public Object ownReader(HttpServletRequest request) {
        return new StateReader(request.getParameter("state")).readObject();
    }
}

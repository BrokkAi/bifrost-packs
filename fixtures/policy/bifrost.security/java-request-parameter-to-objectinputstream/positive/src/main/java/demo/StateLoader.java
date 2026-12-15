package demo;

import java.io.ByteArrayInputStream;
import java.io.ObjectInputStream;
import java.util.Base64;
import javax.servlet.http.HttpServletRequest;

public class StateLoader {
    public Object load(HttpServletRequest request) throws Exception {
        String state = request.getParameter("state").replace('-', '+');
        return read(Base64.getDecoder().decode(state));
    }

    public Object first(HttpServletRequest request) throws Exception {
        String[] states = request.getParameterValues("state");
        String state = states[0];
        return read(Base64.getDecoder().decode(state));
    }

    public Object latin1(HttpServletRequest request) throws Exception {
        byte[] raw = request.getParameter("state").getBytes("ISO-8859-1");
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        return in.readObject();
    }

    public Object template(HttpServletRequest request) throws Exception {
        String state = "PREFIX:TOKEN".replace("PREFIX:", "").replace("TOKEN", request.getParameter("state"));
        return read(Base64.getDecoder().decode(state));
    }

    private static Object read(byte[] raw) throws Exception {
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        return in.readObject();
    }
}

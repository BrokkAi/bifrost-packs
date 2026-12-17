package demo;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.ObjectInputStream;
import java.util.Base64;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;

public class LessonController {
    @PostMapping("/task")
    public String completed(@RequestParam String token) throws IOException {
        String b64token = token.replace('-', '+').replace('_', '/');
        try (ObjectInputStream ois =
                new ObjectInputStream(new ByteArrayInputStream(Base64.getDecoder().decode(b64token)))) {
            Object value = ois.readObject();
            return value.toString();
        } catch (ClassNotFoundException e) {
            return "invalid";
        }
    }

    @PostMapping("/direct")
    public Object direct(@RequestParam("state") String state) throws Exception {
        byte[] raw = Base64.getDecoder().decode(state);
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        return in.readUnshared();
    }
}

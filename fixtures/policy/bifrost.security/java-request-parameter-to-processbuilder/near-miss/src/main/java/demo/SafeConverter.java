package demo;

import java.nio.file.Files;
import java.nio.file.Path;
import javax.servlet.http.HttpServletRequest;
import org.springframework.web.bind.annotation.RequestParam;

public class SafeConverter {
    private static final Path INPUT = Path.of("/var/tmp/input.txt");

    public Process constant(HttpServletRequest request) throws Exception {
        if (request.getParameter("flag") == null) {
            return null;
        }
        return new ProcessBuilder("docling", "--to", "md").start();
    }

    public Process chosen(HttpServletRequest request) throws Exception {
        String flag;
        switch (request.getParameter("format")) {
            case "md":
                flag = "--to=md";
                break;
            case "html":
                flag = "--to=html";
                break;
            default:
                throw new IllegalArgumentException("unknown format");
        }
        return new ProcessBuilder("docling", flag).start();
    }

    public Process fileContent(HttpServletRequest request) throws Exception {
        Files.writeString(INPUT, request.getParameter("text"));
        return new ProcessBuilder("docling", INPUT.toString()).start();
    }

    public Process notAHandler(@RequestParam String flag) throws Exception {
        return new ProcessBuilder("docling", flag).start();
    }

    public void ownCommand(HttpServletRequest request, Job job) {
        job.command("docling", request.getParameter("flag"));
    }
}

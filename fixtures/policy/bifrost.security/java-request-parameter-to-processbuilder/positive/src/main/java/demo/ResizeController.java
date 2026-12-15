package demo;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

public class ResizeController {
    @GetMapping("/resize")
    public Process resize(@RequestParam("size") String size) throws Exception {
        return new ProcessBuilder("convert", "in.png", "-resize", size + "%", "out.png")
                .redirectErrorStream(true)
                .start();
    }
}

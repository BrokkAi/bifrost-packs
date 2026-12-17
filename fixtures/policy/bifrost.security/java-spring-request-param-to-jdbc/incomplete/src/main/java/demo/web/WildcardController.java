package demo.web;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import org.springframework.web.bind.annotation.*;

@RestController
public class WildcardController {
    private final Connection connection;

    public WildcardController(Connection connection) {
        this.connection = connection;
    }

    @PostMapping("/login")
    public boolean login(@RequestParam String username) throws SQLException {
        Statement statement = connection.createStatement();
        ResultSet results = statement.executeQuery("SELECT * FROM users WHERE name = '" + username + "'");
        return results.next();
    }
}

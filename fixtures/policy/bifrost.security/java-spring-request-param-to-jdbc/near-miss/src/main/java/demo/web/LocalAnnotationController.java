package demo.web;

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;
import org.springframework.web.bind.annotation.PostMapping;

public class LocalAnnotationController {
    private final Connection connection;

    public LocalAnnotationController(Connection connection) {
        this.connection = connection;
    }

    @PostMapping("/local")
    public boolean local(@RequestParam String query) throws SQLException {
        Statement statement = connection.createStatement();
        return statement.execute(query);
    }

    public boolean unannotated(String query) throws SQLException {
        Statement statement = connection.createStatement();
        return statement.execute(query);
    }
}

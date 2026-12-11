package demo.web;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;

public class SafeQueries {
    private final Connection connection;

    public SafeQueries(Connection connection) {
        this.connection = connection;
    }

    @GetMapping("/users/count")
    public boolean constantQuery(@org.springframework.web.bind.annotation.RequestParam String token) throws SQLException {
        if (token.isEmpty()) {
            return false;
        }
        Statement statement = connection.createStatement();
        ResultSet results = statement.executeQuery("SELECT COUNT(*) FROM users");
        return results.next();
    }

    @PostMapping("/users/find")
    public boolean prepared(@org.springframework.web.bind.annotation.RequestParam String name) throws SQLException {
        PreparedStatement statement = connection.prepareStatement("SELECT * FROM users WHERE name = ?");
        statement.setString(1, name);
        ResultSet results = statement.executeQuery();
        return results.next();
    }
}

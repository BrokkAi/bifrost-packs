package demo.web;

import demo.data.UserQueries;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class LessonController {
    private final Connection connection;
    private final UserQueries queries;

    public LessonController(Connection connection, UserQueries queries) {
        this.connection = connection;
        this.queries = queries;
    }

    @PostMapping("/lesson/query")
    public boolean query(@RequestParam String query) throws SQLException {
        Statement statement = connection.createStatement();
        ResultSet results = statement.executeQuery(query);
        return results.next();
    }

    @PostMapping("/lesson/name")
    public boolean byName(@RequestParam("name") String name) throws SQLException {
        Statement statement = connection.createStatement();
        return statement.execute("SELECT * FROM users WHERE name = '" + name + "'");
    }

    @PostMapping("/lesson/qualified")
    public boolean qualified(@org.springframework.web.bind.annotation.RequestParam String id) throws SQLException {
        Statement statement = connection.createStatement();
        ResultSet results = statement.executeQuery("SELECT * FROM users WHERE id = " + id);
        return results.next();
    }

    @PostMapping("/lesson/department")
    public boolean department(@RequestParam(value = "department", required = false) String department) throws SQLException {
        return queries.countByDepartment(department) > 0;
    }
}

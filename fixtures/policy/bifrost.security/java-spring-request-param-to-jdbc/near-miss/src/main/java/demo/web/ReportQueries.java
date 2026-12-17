package demo.web;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import org.springframework.web.bind.annotation.RequestParam;

/** Not a handler: no request-mapping annotation, so Spring never binds request data here. */
public class ReportQueries {
    private final Connection connection;

    public ReportQueries(Connection connection) {
        this.connection = connection;
    }

    public boolean monthly() throws SQLException {
        return runReport("SELECT * FROM monthly_report");
    }

    boolean runReport(@RequestParam String sql) throws SQLException {
        Statement statement = connection.createStatement();
        ResultSet results = statement.executeQuery(sql);
        return results.next();
    }
}

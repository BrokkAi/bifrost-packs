package demo.data;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class UserQueries {
    private final Connection connection;

    public UserQueries(Connection connection) {
        this.connection = connection;
    }

    public int countByDepartment(String department) throws SQLException {
        Statement statement = connection.createStatement();
        ResultSet results = statement.executeQuery("SELECT COUNT(*) FROM users WHERE department = '" + department + "'");
        return results.next() ? results.getInt(1) : 0;
    }
}

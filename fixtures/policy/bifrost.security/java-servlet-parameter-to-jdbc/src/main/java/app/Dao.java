package app;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.Statement;
import javax.servlet.http.HttpServletRequest;

public class Dao {
    public ResultSet find(HttpServletRequest req, Connection conn) throws Exception {
        String id = req.getParameter("id");
        Statement st = conn.createStatement();
        return st.executeQuery("SELECT * FROM t WHERE id = " + id);
    }

    public boolean run(HttpServletRequest req, Statement st) throws Exception {
        return st.execute("DELETE FROM t WHERE id = " + req.getParameter("id"));
    }

    public ResultSet constant(HttpServletRequest req, Statement st) throws Exception {
        if (req.getParameter("id") == null) {
            return null;
        }
        return st.executeQuery("SELECT * FROM t");
    }
}

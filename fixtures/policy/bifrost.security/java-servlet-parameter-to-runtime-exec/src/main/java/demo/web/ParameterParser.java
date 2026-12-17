package demo.web;

import javax.servlet.http.HttpServletRequest;

final class ParameterParser {
    private final HttpServletRequest request;

    ParameterParser(HttpServletRequest request) {
        this.request = request;
    }

    String getRawParameter(String name) {
        String[] values = request.getParameterValues(name);
        if (values == null) {
            return null;
        }
        String first = values[0];
        return first;
    }
}

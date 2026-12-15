# Strings concatenated on one line inside a list. Bifrost 0.17.0 and later
# report only this case: a split across lines is often a deliberate wrap.


def search_path():
    return ["/usr/local" "/usr/bin", "/opt/bin"]  # finding


def compiler_flags():
    return ["-O2", "-Wall" "-Werror"]  # finding


def separate_entries():
    return ["/usr/local", "/usr/bin", "/opt/bin"]  # near miss: commas


def explicit_join():
    return ["/usr/local" + "/usr/bin", "/opt/bin"]  # near miss: explicit +


def grouped_message():
    return [("first part " "second part"), "/opt/bin"]  # near miss: parenthesized


def outside_list():
    banner = "first part " "second part"  # near miss: not in a list
    return banner

<?php
function preferences(): mixed
{
    return json_decode($_COOKIE['prefs'], true);
}

function defaults(): mixed
{
    $theme = $_GET['theme'];

    return [$theme, unserialize('a:1:{s:4:"size";i:10;}')];
}

function stored(array $row): mixed
{
    return unserialize($row['settings']);
}

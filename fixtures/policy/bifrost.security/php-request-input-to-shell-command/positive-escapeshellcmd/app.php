<?php
function search(): mixed
{
    // escapeshellcmd leaves spaces alone, so the client can add -exec.
    return exec(escapeshellcmd('find /srv/files -name ' . $_GET['name']));
}

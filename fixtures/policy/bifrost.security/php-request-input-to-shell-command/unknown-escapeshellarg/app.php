<?php
function ping(): ?string
{
    return shell_exec('ping -c 1 ' . escapeshellarg($_POST['host']));
}

function archive(): void
{
    $dir = escapeshellarg($_GET['dir']);
    system("tar cf backup.tar $dir");
}

function anyProgram(): mixed
{
    return exec(escapeshellarg($_GET['program']));
}

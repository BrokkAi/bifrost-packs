<?php
function cast(): mixed
{
    return exec('kill ' . (int) $_GET['pid']);
}

function castFirst(): mixed
{
    $pid = (int) $_GET['pid'];

    return exec('kill ' . $pid);
}

function address(): ?string
{
    if (!filter_var($_GET['ip'], FILTER_VALIDATE_IP)) {
        return null;
    }

    return shell_exec('ping -c 1 ' . $_GET['ip']);
}

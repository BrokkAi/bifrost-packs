<?php
function ping(): ?string
{
    return shell_exec('ping -c 1 ' . $_POST['host']);
}

function archive(): void
{
    $dir = trim($_GET['dir']);
    $command = "tar cf backup.tar {$dir}";
    system($command);
}

function log(): void
{
    passthru('logger ' . $_SERVER['HTTP_USER_AGENT']);
}

function tool(): mixed
{
    return popen($_REQUEST['tool'], 'r');
}

function action(): mixed
{
    if ($_POST['action'] === 'list') {
        return exec('ls ' . $_POST['path']);
    }

    return null;
}

function lookup(): ?string
{
    return run('dig ' . $_COOKIE['domain']);
}

function run(string $command): ?string
{
    return shell_exec($command);
}

function castAndUncast(): mixed
{
    return exec('head -n ' . (int) $_GET['lines'] . ' ' . $_GET['file']);
}

function castAndVariable(): mixed
{
    $file = $_GET['file'];

    return exec('head -n ' . (int) $_GET['lines'] . ' ' . $file);
}

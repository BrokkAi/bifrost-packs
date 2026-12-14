<?php
function listed(): mixed
{
    $command = $_GET['command'];
    if (!in_array($command, ['uptime', 'df'], true)) {
        return null;
    }

    return exec($command);
}

function matched(): mixed
{
    $command = match ($_GET['command']) {
        'up' => 'uptime',
        default => 'df',
    };

    return exec($command);
}

function mapped(): mixed
{
    $commands = ['up' => 'uptime', 'disk' => 'df'];

    return exec($commands[$_GET['command']]);
}

function constant(): mixed
{
    $command = $_GET['command'];
    if ($command !== SAFE) {
        return null;
    }

    return exec($command);
}

function mixedCaseConstant(): mixed
{
    $command = $_GET['command'];
    if ($command !== Allowed) {
        return null;
    }

    return exec($command);
}

<?php
// Quoting makes one argument of a string command safe. It is not proof of safety
// for the array form on Windows, or when it quotes the whole command. So no
// spelling of it gives a clean run.
function convertImage(): mixed
{
    $pipes = [];
    $name = escapeshellarg($_GET['name']);
    return proc_open('convert ' . $name, [], $pipes);
}

function convertWithBatchFile(): mixed
{
    $pipes = [];
    return proc_open(['convert.bat', escapeshellarg($_GET['name'])], [], $pipes);
}

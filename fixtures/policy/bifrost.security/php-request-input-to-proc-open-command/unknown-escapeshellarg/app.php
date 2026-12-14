<?php
// Quoting makes a string command safe. It is not proof of safety for the array
// form on Windows, so a proc_open call next to escapeshellarg is undecided.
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

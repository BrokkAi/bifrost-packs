<?php
// The request value is the replacement that str_replace puts into a fixed
// command template, so it reaches the shell command.
function convertImage(): mixed
{
    $pipes = [];
    $command = str_replace('{file}', $_GET['file'], 'convert {file} out.png');
    return proc_open($command, [], $pipes);
}

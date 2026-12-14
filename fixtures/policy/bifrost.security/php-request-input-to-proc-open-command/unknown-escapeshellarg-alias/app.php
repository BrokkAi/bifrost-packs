<?php
use function escapeshellarg as quote;

// The client still chooses the program.
function runTool(): mixed
{
    $pipes = [];
    return proc_open(quote($_GET['tool']), [], $pipes);
}

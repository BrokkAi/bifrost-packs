<?php
// The request value only selects whether a constant command runs.
function convertImage(): mixed
{
    $pipes = [];
    $mode = $_GET['mode'];
    if ($mode === 'thumbnail') {
        return proc_open(['convert', 'in.png', 'out.png'], [], $pipes);
    }
    return null;
}

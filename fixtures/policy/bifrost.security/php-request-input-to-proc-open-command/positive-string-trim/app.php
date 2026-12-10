<?php
// trim keeps the request value in the command. The reviewed result-use
// summary must carry it to the result, or the run is a false clean.
function runTool(): mixed
{
    $pipes = [];
    $command = trim($_GET['cmd']);
    return proc_open($command, [], $pipes, '/srv/tools');
}

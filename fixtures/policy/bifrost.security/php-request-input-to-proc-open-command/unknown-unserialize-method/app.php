<?php
// unserialize passes the request data to Job::__unserialize, which runs it. The
// engine does not follow that call, so the run must not be clean.
final class Job
{
    public function __unserialize(array $data): void
    {
        $pipes = [];
        proc_open($data['command'], [], $pipes);
    }
}

function restore(): mixed
{
    return unserialize($_GET['job']);
}

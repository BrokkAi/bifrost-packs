<?php
function listing(): array
{
    $label = $_GET['label'];
    exec('ls', $lines);

    return [$label, $lines];
}

function secondCommand(): ?string
{
    exec('cat /srv/jobs/' . $_GET['job'], $lines);

    return shell_exec($lines[0]);
}

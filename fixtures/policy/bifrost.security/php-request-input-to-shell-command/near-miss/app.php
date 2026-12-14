<?php
function uptime(): array
{
    $label = $_GET['label'];
    $last = exec('uptime');
    passthru('date', $status);

    return [$label, $last, $status];
}

function disk(): ?string
{
    if ($_GET['full'] === '1') {
        return shell_exec('df -h');
    }

    return shell_exec('df');
}

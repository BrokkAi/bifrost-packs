<?php
function uptime(): array
{
    $label = $_GET['label'];
    exec('uptime', $lines, $status);

    return [$label, $lines, $status];
}

function disk(): ?string
{
    if ($_GET['full'] === '1') {
        return shell_exec('df -h');
    }

    return shell_exec('df');
}

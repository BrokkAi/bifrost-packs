<?php
// A child process can use the network, and unserialize can run a method of the
// project's own classes. bifrost.php-process-summaries and
// bifrost.php-data-summaries declare a possible network effect, so each selected
// function is a finding.
namespace App;

function download(): string|false|null
{
    return \shell_exec('curl -s https://files.example.com/report.txt');
}

function upload(): string|false
{
    return \exec('scp report.txt files.example.com:');
}

function sync(): void
{
    \passthru('rsync -a reports/ files.example.com:reports/');
}

function mailer(): mixed
{
    return \popen('sendmail -t', 'w');
}

function restore(string $state): mixed
{
    return \unserialize($state);
}

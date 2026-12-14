<?php
// A child process can use the network. bifrost.php-process-summaries declares a
// possible network effect, so each selected function is a finding.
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

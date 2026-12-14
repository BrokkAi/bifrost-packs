<?php
// Each selected function can write to, close or change something on another
// machine: the URL wrappers accept ftp:// for these builtins, and a stream can
// be a socket. The summaries in bifrost.php.result-use-obligations declare a
// possible network effect, so each one is a finding.
namespace App;

function upload(string $report): int|false
{
    return \file_put_contents('ftp://files.example.com/report.txt', $report);
}

function send($socket, string $line): int|false
{
    return \fwrite($socket, $line);
}

function hangUp($socket): bool
{
    return \fclose($socket);
}

function removeRemote(): bool
{
    return \unlink('ftp://files.example.com/report.txt');
}

function renameRemote(): bool
{
    return \rename('ftp://files.example.com/a.txt', 'ftp://files.example.com/b.txt');
}

function createRemote(): bool
{
    return \mkdir('ftp://files.example.com/reports');
}

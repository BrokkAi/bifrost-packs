<?php

function contained(): void
{
    $base = realpath('/var/reports');
    $path = realpath($base . '/' . $_GET['file']);
    if ($path === false || !str_starts_with($path, $base . '/')) {
        http_response_code(404);
        return;
    }
    readfile($path);
}

function allowList(): void
{
    if (!in_array($_GET['file'], ['summary.pdf', 'detail.pdf'], true)) {
        http_response_code(404);
        return;
    }
    readfile('/var/reports/' . $_GET['file']);
}

function pattern(): void
{
    $name = $_GET['file'];
    if (!preg_match('/^[a-z0-9_-]+\.txt$/', $name)) {
        return;
    }
    unlink('/var/tmp/' . $name);
}

function realpathOnly(): void
{
    readfile(realpath('/var/reports/' . $_GET['file']));
}

function wrongCheck(): void
{
    $name = $_GET['file'];
    if (strpos($name, '..') === 0) {
        return;
    }
    readfile('/var/reports/' . $name);
}

function matchedName(): void
{
    $file = $_GET['file'];
    $kind = match ($file) {
        'terms.pdf', 'privacy.pdf' => 'legal',
        default => throw new InvalidArgumentException('unknown file'),
    };
    readfile('/srv/' . $kind . '/' . $file);
}

function switchedName(): void
{
    switch ($_GET['file']) {
        case 'terms.pdf':
        case 'privacy.pdf':
            readfile('/srv/legal/' . $_GET['file']);
            break;
    }
}

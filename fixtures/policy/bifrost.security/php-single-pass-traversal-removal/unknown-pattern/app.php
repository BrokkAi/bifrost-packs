<?php

const FORBIDDEN = ['../', '..\\'];

function clean(string $path, array $search, string $separator, string $pattern): string
{
    $path = str_replace($search, '', $path);
    $path = str_replace(FORBIDDEN, '', $path);
    $path = str_replace(['../', $separator], '', $path);
    $path = str_replace(['../', '..\\', '..', '*'], '', $path);
    $path = preg_replace($pattern, '', $path);
    return preg_replace('!^/(\.\./)+!', '', $path);
}

function fromRequest(string $value): string
{
    return str_replace($value, '', $_GET['file']);
}

function arrays(string $path): string
{
    $path = preg_replace(['#\.\./#', '#//+#'], '', $path);
    return str_replace(['../', '..\\', '/'], '', $path);
}

function named(string $path, array $search): string
{
    return str_replace(search: $search, replace: '', subject: $path);
}

function namedArray(string $path): string
{
    return str_replace(search: ['../'], replace: '', subject: $path);
}

function oneSeparator(string $path): string
{
    $path = str_replace(['../', '..', '/'], '', $path);
    return str_replace(['\\..', '/'], '', $path);
}

function limited(string $path): string
{
    $path = preg_replace('#\.{2,}/#', '', $path, 1);
    $path = preg_replace('#\.{2,}/#', '', $path, limit: 1);
    $path = preg_replace('#\.{2,}/#', '', $path, null);
    return preg_replace(pattern: '#\.{2,}/#', replacement: '', subject: $path, limit: 1);
}

function partlyNamed(string $path): string
{
    $path = str_replace(['../', '..\\'], replace: '', subject: $path);
    return preg_replace('#^\.\./#', '', subject: $path);
}

function spelling(string $path): string
{
    return Str_Replace('../', '', $path);
}

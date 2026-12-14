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

<?php
// The same summary pack models these string builtins. They only transform their
// arguments, also when the text is a URL, so the boundary stays clean.
namespace App;

function clean(): string
{
    return \trim(' ftp://files.example.com/report.txt ');
}

function secure(string $url): string
{
    return \str_replace('http://', 'https://', $url);
}

function scheme(string $url): string
{
    return \strtolower(\substr($url, 0, 5));
}

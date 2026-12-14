<?php

namespace App\Support;

function str_replace(string $search, string $replace, string $text): string
{
    while (strpos($text, $search) !== false) {
        $text = \str_replace($search, $replace, $text);
    }
    return $text;
}

function clean(string $name): string
{
    return str_replace('../', '', $name);
}

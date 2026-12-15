<?php

function hostAllowList(): string|bool|null
{
    $url = $_GET['url'];
    $host = parse_url($url, PHP_URL_HOST);
    if (!in_array($host, ['api.example.com', 'cdn.example.com'], true)) {
        return null;
    }
    $ch = curl_init($url);
    return curl_exec($ch);
}

function prefix(): array|false|null
{
    $url = $_GET['url'];
    if (!str_starts_with($url, 'https://cdn.example.com/')) {
        return null;
    }
    return get_headers($url);
}

function schemeOnly(): string|bool|null
{
    $url = $_GET['url'];
    if (!preg_match('#^https?://#i', $url)) {
        return null;
    }
    $ch = curl_init($url);
    return curl_exec($ch);
}

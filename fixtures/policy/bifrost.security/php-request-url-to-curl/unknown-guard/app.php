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

function matchedFeed(): string|bool
{
    $url = match ($_GET['feed']) {
        'news' => 'https://example.com/news.xml',
        default => $_GET['feed'],
    };
    $ch = curl_init($url);
    return curl_exec($ch);
}

function switchedFeed(): string|bool
{
    switch ($_GET['url']) {
        case 'https://example.com/a.xml':
        case 'https://example.com/b.xml':
            $ch = curl_init($_GET['url']);
            return curl_exec($ch);
    }
    return false;
}

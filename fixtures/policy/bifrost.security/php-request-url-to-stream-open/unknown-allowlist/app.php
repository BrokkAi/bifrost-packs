<?php

const HOSTS = ['feeds.example', 'news.example'];
const FEED = 'https://feeds.example/news.xml';

function hostInList(): string|false
{
    $url = filter_var($_GET['url'], FILTER_VALIDATE_URL);
    if (!in_array(parse_url($url, PHP_URL_HOST), HOSTS, true)) {
        return false;
    }
    return file_get_contents($url);
}

function schemeAndHost(): string|false
{
    $url = $_GET['url'];
    $parts = parse_url($url);
    if ($parts['scheme'] !== 'https' || $parts['host'] !== 'feeds.example') {
        return false;
    }
    return file_get_contents($url);
}

function hostCompared(): string|false
{
    if (parse_url($_GET['url'], PHP_URL_HOST) === 'feeds.example') {
        return file_get_contents($_GET['url']);
    }
    return false;
}

function yodaCompared(): string|false
{
    $url = $_GET['url'];
    if ('feeds.example' !== parse_url($url, PHP_URL_HOST)) {
        return false;
    }
    return file_get_contents($url);
}

function prefix(): mixed
{
    $url = $_POST['url'];
    if (!str_starts_with($url, 'https://feeds.example/')) {
        return null;
    }
    return fopen($url, 'rb');
}

function switched(): string|false
{
    switch ($_GET['url']) {
        case 'https://feeds.example/news.xml':
            return file_get_contents($_GET['url']);
    }
    return false;
}

function parenthesized(): string|false
{
    if (('https://feeds.example/news.xml') === ($_GET['url'])) {
        return file_get_contents($_GET['url']);
    }
    return false;
}

function shortConstant(): string|false
{
    return $_GET['url'] === FEED ? file_get_contents($_GET['url']) : false;
}

final class Fetcher
{
    private const HOST = 'feeds.example';

    public function constantHost(): string|false
    {
        $host = parse_url($_GET['url'], PHP_URL_HOST);
        if ($host !== self::HOST) {
            return false;
        }
        return file_get_contents($_GET['url']);
    }

    public function ownCheck(): string|false
    {
        $url = $_GET['url'];
        if (!$this->isAllowed($url)) {
            return false;
        }
        return file_get_contents($url);
    }

    private function isAllowed(string $url): bool
    {
        return in_array(parse_url($url, PHP_URL_HOST), HOSTS, true);
    }
}

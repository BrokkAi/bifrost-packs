<?php

function feed(): string|false
{
    $url = $_GET['url'];
    if (!in_array($url, ['https://feeds.example/news.xml'], true)) {
        return false;
    }
    return fetch($url);
}

function fetch(string $url): string|false
{
    return file_get_contents($url);
}

<?php

function fixedUrl(): string|false
{
    return file_get_contents('https://feeds.example/news.xml');
}

function shippedFile(): string|false
{
    return file_get_contents(__DIR__ . '/feed.json');
}

function requestBody(): string|false
{
    return file_get_contents('php://input');
}

function fixedStream(): mixed
{
    return fopen('https://feeds.example/news.xml', 'rb');
}

function requestedPage(): string|false
{
    $page = $_GET['page'];
    return file_get_contents('https://feeds.example/news.xml');
}

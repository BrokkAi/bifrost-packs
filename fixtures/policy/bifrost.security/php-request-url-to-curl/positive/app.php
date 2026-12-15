<?php

function proxy(): string|bool
{
    $ch = curl_init($_GET['url']);
    return curl_exec($ch);
}

function trimmed(): string|bool
{
    $ch = curl_init(trim($_POST['feed']));
    return curl_exec($ch);
}

function headers(): array|false
{
    return get_headers($_REQUEST['site']);
}

function validated(): string|bool|null
{
    $url = filter_var($_GET['url'], FILTER_VALIDATE_URL);
    if ($url === false) {
        return null;
    }
    $ch = curl_init($url);
    return curl_exec($ch);
}

function named(): string|bool
{
    $ch = curl_init(url: $_COOKIE['endpoint']);
    return curl_exec($ch);
}

final class Webhooks
{
    public function ping(): array|false
    {
        return get_headers($_POST['callback'], true);
    }
}

function checkRedirect(string $url): string
{
    $ch = curl_init($_GET['url']);
    curl_exec($ch);
    return checkCode($url);
}

function checkCode(string $url): string
{
    return $url;
}

function stringCast(): string|bool
{
    $ch = curl_init((string) $_GET['url']);
    return curl_exec($ch);
}

function castResult(): bool
{
    return (bool) get_headers($_GET['url']);
}

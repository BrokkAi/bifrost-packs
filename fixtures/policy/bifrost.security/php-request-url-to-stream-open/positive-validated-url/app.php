<?php

function filteredValue(): string|false
{
    $url = filter_var($_GET['url'], FILTER_VALIDATE_URL);
    return file_get_contents($url);
}

function strictCheck(): string|false
{
    $url = $_GET['url'];
    if (filter_var($url, FILTER_VALIDATE_URL) !== false) {
        return file_get_contents($url);
    }
    return false;
}

function earlyReturn(): mixed
{
    $url = $_POST['url'];
    if (!filter_var($url, FILTER_VALIDATE_URL)) {
        return null;
    }
    return fopen($url, 'rb');
}

function assignedInCheck(): string|false
{
    if ($url = filter_var($_POST['url'], FILTER_VALIDATE_URL)) {
        return file_get_contents($url);
    }
    return false;
}

function postOnly(): string|false
{
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
        return false;
    }
    return file_get_contents(filter_var($_POST['url'], FILTER_VALIDATE_URL));
}

function throughHelper(): string|false
{
    return fetch($_REQUEST['url']);
}

function fetch(string $url): string|false
{
    return file_get_contents($url);
}

function upperCaseFalse(): string|false
{
    if (filter_var($_POST['url'], FILTER_VALIDATE_URL) === FALSE) {
        return false;
    }
    return file_get_contents($_POST['url']);
}

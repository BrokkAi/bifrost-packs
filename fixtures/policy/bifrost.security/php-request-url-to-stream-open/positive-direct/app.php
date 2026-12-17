<?php

function preview(): string|false
{
    return file_get_contents($_GET['url']);
}

function trimmed(): string|false
{
    return file_get_contents(trim($_POST['url']));
}

function named(): string|false
{
    return file_get_contents(filename: $_COOKIE['feed']);
}

function report(): string|false
{
    return file_get_contents('/srv/reports/' . $_GET['name']);
}

final class Importer
{
    public function open(): mixed
    {
        return fopen($_REQUEST['url'], 'rb');
    }
}

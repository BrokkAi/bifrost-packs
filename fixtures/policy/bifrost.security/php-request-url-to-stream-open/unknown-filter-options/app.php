<?php

function withFlags(): string|false
{
    return file_get_contents(filter_var($_GET['url'], FILTER_VALIDATE_URL, FILTER_FLAG_PATH_REQUIRED));
}

function withDefault(): string|false
{
    $options = ['options' => ['default' => $_GET['url']]];
    return file_get_contents(filter_var('invalid', FILTER_VALIDATE_URL, $options));
}

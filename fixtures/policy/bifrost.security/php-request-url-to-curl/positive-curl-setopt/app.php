<?php

function setUrl(): string|bool
{
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $_POST['target']);
    return curl_exec($ch);
}

function optionArray(): string|bool
{
    $ch = curl_init();
    curl_setopt_array($ch, [
        CURLOPT_URL => $_GET['url'],
        CURLOPT_RETURNTRANSFER => true,
    ]);
    return curl_exec($ch);
}

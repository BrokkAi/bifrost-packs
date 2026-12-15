<?php

function userAgent(): string|bool
{
    $ch = curl_init('https://api.example.com/v1/rates');
    curl_setopt($ch, CURLOPT_USERAGENT, $_GET['ua']);
    return curl_exec($ch);
}

function postFields(): string|bool
{
    $ch = curl_init();
    curl_setopt_array($ch, [
        CURLOPT_URL => 'https://api.example.com/search',
        CURLOPT_POSTFIELDS => $_POST['q'],
    ]);
    return curl_exec($ch);
}

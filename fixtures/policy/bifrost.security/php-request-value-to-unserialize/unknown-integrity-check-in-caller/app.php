<?php
function signedCookie(string $key): mixed
{
    if (!hash_equals(hash_hmac('sha256', $_COOKIE['state'], $key), $_COOKIE['sig'])) {
        return null;
    }

    return decode($_COOKIE['state']);
}

function decode(string $text): mixed
{
    return unserialize($text);
}

<?php
function signedCookie(string $key): mixed
{
    $data = $_COOKIE['state'];
    if (!hash_equals(hash_hmac('sha256', $data, $key), $_COOKIE['sig'])) {
        return null;
    }

    return unserialize($data);
}

function checksumBody(): mixed
{
    $body = file_get_contents('php://input');
    if (md5($body) !== $_GET['sum']) {
        return null;
    }

    return unserialize($body);
}

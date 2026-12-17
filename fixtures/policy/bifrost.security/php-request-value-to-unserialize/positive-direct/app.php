<?php
function preferences(): mixed
{
    return unserialize(base64_decode($_COOKIE['prefs']));
}

function cart(): mixed
{
    $raw = stripslashes(urldecode($_POST['cart']));

    return @unserialize($raw);
}

function body(): mixed
{
    return unserialize(data: file_get_contents('php://input'));
}

function fromHelper(): mixed
{
    return decode($_REQUEST['state'] ?? '');
}

function decode(string $text): mixed
{
    return unserialize($text);
}

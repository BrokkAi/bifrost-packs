<?php

function ping(): mixed
{
    return fsockopen($_GET['host'], 80);
}

function tls(): mixed
{
    return fsockopen('ssl://' . $_POST['host'], 443);
}

function trimmed(): mixed
{
    return fsockopen(trim($_COOKIE['host']), 25);
}

function client(): mixed
{
    return stream_socket_client("tcp://{$_GET['host']}:80");
}

function named(): mixed
{
    return stream_socket_client(address: $_REQUEST['address']);
}

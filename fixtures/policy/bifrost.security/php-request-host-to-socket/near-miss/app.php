<?php

function fixedHost(): mixed
{
    return fsockopen('status.example', 80);
}

function fixedAddress(): mixed
{
    return stream_socket_client('tcp://status.example:80');
}

function requestedPage(): mixed
{
    $page = $_GET['page'];
    return fsockopen('status.example', 80);
}

<?php

function checkedHost(): mixed
{
    $host = $_GET['host'];
    if (parse_url("http://$host", PHP_URL_HOST) === 'status.example') {
        return fsockopen($host, 80);
    }
    return null;
}

function earlyReturn(): mixed
{
    $host = $_POST['host'];
    if (parse_url('http://' . $host, PHP_URL_HOST) !== 'status.example') {
        return null;
    }
    return stream_socket_client("tcp://$host:80");
}

function throughHelper(): mixed
{
    return connect($_REQUEST['host']);
}

function connect(string $host): mixed
{
    return fsockopen($host, 80);
}

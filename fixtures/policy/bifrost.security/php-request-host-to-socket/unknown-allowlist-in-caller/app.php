<?php

function status(): mixed
{
    $host = $_GET['host'];
    if (!in_array($host, ['status.example'], true)) {
        return null;
    }
    return connect($host);
}

function connect(string $host): mixed
{
    return fsockopen($host, 80);
}

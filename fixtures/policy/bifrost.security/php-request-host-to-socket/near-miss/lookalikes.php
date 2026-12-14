<?php

namespace Monitor;

final class Pool
{
    public function fsockopen(string $name): string
    {
        return 'pooled ' . $name;
    }
}

function stream_socket_client(string $address): string
{
    return 'stub ' . $address;
}

function pooled(Pool $pool): string
{
    return $pool->fsockopen($_GET['name']);
}

function ownClient(): string
{
    return stream_socket_client($_GET['name']);
}

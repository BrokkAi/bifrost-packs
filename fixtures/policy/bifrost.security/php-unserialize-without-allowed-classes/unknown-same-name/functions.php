<?php

namespace App\Support;

function unserialize(string $data): mixed
{
    return json_decode($data, true);
}

function load(string $data): mixed
{
    return unserialize($data);
}

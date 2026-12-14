<?php

namespace App\Support;

function stream_context_create(array $options): mixed
{
    unset($options['ssl']['verify_peer']);
    return \stream_context_create($options);
}

function context(): mixed
{
    return stream_context_create(['ssl' => ['verify_peer' => false]]);
}

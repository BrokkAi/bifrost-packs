<?php

function values(bool $verify, array $ssl, array $options, array $params, string $scheme): array
{
    return [
        stream_context_create(['ssl' => ['verify_peer' => $verify]]),
        stream_context_create(['ssl' => ['allow_self_signed' => !$verify]]),
        stream_context_create(['ssl' => $ssl]),
        stream_context_create(['ssl' => [...$ssl, 'cafile' => 'ca.pem']]),
        stream_context_create([$scheme => ['verify_peer' => false]]),
        stream_context_create($options),
        stream_context_create(['ssl' => ['verify_peer' => true]] + $options),
        stream_context_create([], $params),
    ];
}

function pinned(string $fingerprint): mixed
{
    return stream_context_create(['ssl' => ['verify_peer' => false, 'peer_fingerprint' => $fingerprint]]);
}

function server(): mixed
{
    return stream_context_create(['ssl' => ['local_cert' => 'server.pem', 'verify_peer' => false]]);
}

function indirect(array $all): array
{
    return array_map(stream_context_create(...), $all);
}

function spelling(): mixed
{
    return STREAM_CONTEXT_CREATE(['ssl' => ['verify_peer' => false]]);
}

function overridden(array $overrides): array
{
    return [
        stream_context_create(['ssl' => ['verify_peer' => false, ...$overrides]]),
        stream_context_create(['ssl' => ['verify_peer' => false, 'verify_peer' => true]]),
        stream_context_create(['ssl' => ['verify_peer' => false, $overrides[0] => true]]),
        stream_context_create(['ssl' => ['verify_peer' => false]], $overrides),
        stream_context_create(['ssl' => ['verify_peer' => false, ...($overrides ?? [])]]),
        stream_context_create(params: $overrides, options: ['ssl' => ['verify_peer' => false]]),
        stream_context_create([], ['options' => ['ssl' => ['verify_peer' => null]]]),
        stream_context_create(['ssl' => [...$overrides, 'verify_peer' => false]]),
        stream_context_create([], params: ['options' => ['ssl' => ['verify_peer' => false]]]),
        stream_context_create([], ['notification' => null] + ['options' => ['ssl' => ['verify_peer' => false]]]),
    ];
}

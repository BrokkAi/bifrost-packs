<?php

namespace App\Http;

final class Feed
{
    public function verified(string $bundle): mixed
    {
        return stream_context_create(['ssl' => [
            'verify_peer' => true,
            'verify_peer_name' => true,
            'allow_self_signed' => false,
            'cafile' => $bundle,
        ]]);
    }

    public function wordIsTrue(): mixed
    {
        return stream_context_create(['ssl' => ['verify_peer' => 'false']]);
    }

    public function otherWrapper(string $header, callable $notify): mixed
    {
        return stream_context_create(
            ['http' => ['header' => ['Accept: text/plain', $header], 'ignore_errors' => false]],
            ['notification' => $notify]
        );
    }

    public function empty(): array
    {
        return [stream_context_create(), stream_context_create(null), stream_context_create([])];
    }

    public function pinned(): mixed
    {
        return stream_context_create(['ssl' => [
            'verify_peer' => false,
            'peer_fingerprint' => ['sha256' => 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'],
        ]]);
    }

    public function textOnly(): mixed
    {
        return stream_context_create(['ssl' => [
            // 'verify_peer' => false,
            'SNI_enabled' => true,
            'ciphers' => "'verify_peer' => false",
        ]]);
    }

    public function otherMethod(Factory $factory): mixed
    {
        return $factory->stream_context_create(['ssl' => ['verify_peer' => false]]);
    }
}

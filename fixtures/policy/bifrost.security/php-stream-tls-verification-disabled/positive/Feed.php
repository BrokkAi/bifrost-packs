<?php

namespace App\Http;

final class Feed
{
    private string $bundle;

    public function read(string $url): string|false
    {
        $context = stream_context_create(['ssl' => ['verify_peer' => false, 'verify_peer_name' => false]]);
        return file_get_contents($url, false, $context);
    }

    public function nameOnly(): mixed
    {
        return \stream_context_create(array(
            "http" => array("timeout" => 5),
            "ssl" => array(
                "cafile" => $this->bundle,
                // the host name differs inside the cluster
                "verify_peer_name" => 0,
            ),
        ));
    }

    public function selfSigned(): mixed
    {
        return stream_context_create(options: ['ssl' => ['allow_self_signed' => true, 'cafile' => $this->bundle]]);
    }

    public function wordIsTrue(): mixed
    {
        return stream_context_create(['ssl' => ['allow_self_signed' => 'false']]);
    }

    public function withParams(callable $notify): mixed
    {
        return stream_context_create(['ssl' => ['verify_peer' => '']], ['notification' => $notify]);
    }

    public function optionsInParams(): mixed
    {
        return stream_context_create([], ['options' => ['ssl' => ['verify_peer' => null]]]);
    }

    public function lazy(): callable
    {
        return function () {
            $this->bundle = '';
            return stream_context_create(['ssl' => ['verify_peer' => false]]);
        };
    }
}

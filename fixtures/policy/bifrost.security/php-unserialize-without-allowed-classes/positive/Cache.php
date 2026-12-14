<?php

namespace App\Cache;

final class RedisStore
{
    public function __construct(private \Redis $redis)
    {
    }

    public function get(string $key): mixed
    {
        return unserialize($this->redis->get($key));
    }

    public function getQualified(string $key): mixed
    {
        return \unserialize($this->redis->get($key));
    }

    public function getNamed(string $key): mixed
    {
        return unserialize(data: $this->redis->get($key));
    }

    public function quiet(string $raw): mixed
    {
        return @unserialize($raw);
    }

    public function all(array $rows): array
    {
        return array_map(fn (string $row) => unserialize($row), $rows);
    }

    public function allowed(string $raw): mixed
    {
        return unserialize($raw, ['allowed_classes' => true]);
    }

    public function allowedLongArray(string $raw): mixed
    {
        return unserialize($raw, array("allowed_classes" => TRUE, 'max_depth' => 16));
    }

    public function allowedNamed(string $raw): mixed
    {
        return unserialize(options: ['allowed_classes' => true], data: $raw);
    }

    public function emptyOptions(string $raw): mixed
    {
        return unserialize($raw, []);
    }

    public function depthOnly(string $raw): mixed
    {
        return unserialize($raw, ['max_depth' => 8]);
    }

    public function remember(array $keys): array
    {
        return array_map(function (string $key) {
            return unserialize($this->redis->get($key));
        }, $keys);
    }
}

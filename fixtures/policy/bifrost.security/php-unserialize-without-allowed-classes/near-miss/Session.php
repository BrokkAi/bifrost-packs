<?php

namespace App\Session;

final class Money
{
}

interface Codec
{
    public function unserialize(string $data): mixed;
}

final class Session implements Codec
{
    public function __construct(private Codec $codec)
    {
    }

    public function scalars(string $raw): mixed
    {
        return unserialize($raw, ['allowed_classes' => false]);
    }

    public function scalarsLongArray(string $raw): mixed
    {
        return \unserialize($raw, array('max_depth' => 4, "allowed_classes" => FALSE,));
    }

    public function listed(string $raw): mixed
    {
        return unserialize($raw, [
            'allowed_classes' => [Money::class, \DateTimeImmutable::class],
        ]);
    }

    public function listedNamed(string $raw): mixed
    {
        return unserialize($raw, options: ['allowed_classes' => array('App\Session\Money')]);
    }

    public function unserialize(string $data): mixed
    {
        return $this->codec->unserialize($data);
    }

    public static function decode(string $data): mixed
    {
        return \App\Session\Legacy::unserialize($data);
    }

    public function restore(string $data, callable $unserialize): mixed
    {
        return $unserialize($data);
    }

    public function text(): string
    {
        return 'unserialize($data) is documented elsewhere';
    }
}

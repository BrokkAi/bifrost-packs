<?php

namespace App\Support;

function curl_setopt($ch, int $option, mixed $value): bool
{
    return \curl_setopt($ch, $option, $option === CURLOPT_SSL_VERIFYPEER ? true : $value);
}

function prepare($ch): void
{
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
}

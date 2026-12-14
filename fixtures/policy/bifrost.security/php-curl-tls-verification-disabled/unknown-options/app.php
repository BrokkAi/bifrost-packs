<?php

const VERIFY = false;

function value($ch, bool $verify): void
{
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, $verify);
    curl_setopt($ch, CURLOPT_SSL_VERIFYHOST, $verify ? 2 : 0);
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, VERIFY);
}

function option($ch, int $option): void
{
    curl_setopt($ch, $option, false);
    curl_setopt($ch, 64, false);
}

function options($ch, array $options, bool $verify): void
{
    curl_setopt_array($ch, $options);
    curl_setopt_array($ch, $options + [CURLOPT_SSL_VERIFYPEER => false]);
    curl_setopt_array($ch, [...$options, CURLOPT_TIMEOUT => 5]);
    curl_setopt_array($ch, [CURLOPT_SSL_VERIFYPEER => $verify]);
}

function pin($ch, string $pin): void
{
    curl_setopt_array($ch, [CURLOPT_SSL_VERIFYPEER => false, CURLOPT_PINNEDPUBLICKEY => $pin]);
}

function indirect($ch, array $arguments): void
{
    curl_setopt(...$arguments);
    array_map(curl_setopt(...), [$ch], [CURLOPT_SSL_VERIFYPEER], [false]);
    Curl_Setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
}

function overridden($ch, array $overrides): void
{
    curl_setopt_array($ch, [CURLOPT_SSL_VERIFYPEER => false, ...$overrides]);
    curl_setopt_array($ch, [CURLOPT_SSL_VERIFYPEER => false, CURLOPT_SSL_VERIFYPEER => true]);
    curl_setopt_array($ch, [CURLOPT_SSL_VERIFYPEER => false, $overrides[0] => true]);
    curl_setopt_array($ch, [...$overrides, CURLOPT_SSL_VERIFYPEER => false]);
    curl_setopt($ch, CURL_VERIFY_OPTION, false);
}

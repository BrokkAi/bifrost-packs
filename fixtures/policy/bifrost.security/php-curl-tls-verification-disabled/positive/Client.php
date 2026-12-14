<?php

namespace App\Http;

final class Client
{
    private const TIMEOUT = 10;

    private $handle;

    public function get(string $url): string|false
    {
        $ch = curl_init($url);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
        curl_setopt($ch, CURLOPT_SSL_VERIFYHOST, 0);
        return curl_exec($ch);
    }

    public function configure(): void
    {
        \curl_setopt($this->handle, \CURLOPT_SSL_VERIFYPEER, FALSE);
        curl_setopt(option: CURLOPT_SSL_VERIFYHOST, value: false, handle: $this->handle);
        curl_setopt($this->handle, CURLOPT_SSL_VERIFYPEER, '0');
        curl_setopt($this->handle, CURLOPT_SSL_VERIFYPEER, null);
    }

    public function wordsAreNotNumbers(): void
    {
        curl_setopt($this->handle, CURLOPT_SSL_VERIFYPEER, 'true');
    }

    public function post(string $url, array $fields): string|false
    {
        $ch = curl_init();
        curl_setopt_array($ch, [
            CURLOPT_URL => $url,
            CURLOPT_POSTFIELDS => $fields,
            CURLOPT_TIMEOUT => self::TIMEOUT,
            // the test server has a self-signed certificate
            CURLOPT_SSL_VERIFYPEER => false,
        ]);
        return curl_exec($ch);
    }

    public function longArray(): void
    {
        curl_setopt_array($this->handle, array(
            \CURLOPT_SSL_VERIFYPEER => true,
            \CURLOPT_SSL_VERIFYHOST => 0
        ));
    }

    public function each(array $handles): void
    {
        array_walk($handles, function ($ch) {
            curl_setopt($ch, CURLOPT_TIMEOUT, $this->handle ? 1 : 2);
            curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
        });
    }
}

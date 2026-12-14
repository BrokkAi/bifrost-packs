<?php

namespace App\Http;

final class Client
{
    private $handle;

    public function verified(string $url, string $bundle): string|false
    {
        $ch = curl_init($url);
        curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, true);
        curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, 1);
        curl_setopt($ch, CURLOPT_SSL_VERIFYHOST, 2);
        curl_setopt($ch, CURLOPT_SSL_VERIFYHOST, '2');
        curl_setopt($ch, CURLOPT_CAINFO, $bundle);
        return curl_exec($ch);
    }

    public function oneStillVerifies(): void
    {
        curl_setopt($this->handle, CURLOPT_SSL_VERIFYHOST, 1);
        curl_setopt($this->handle, CURLOPT_SSL_VERIFYHOST, true);
    }

    public function otherOptions(mixed $value): void
    {
        curl_setopt($this->handle, CURLOPT_FOLLOWLOCATION, false);
        curl_setopt($this->handle, CURLINFO_HEADER_OUT, $value);
    }

    public function optionArray(string $url, string $header): void
    {
        curl_setopt_array($this->handle, [
            CURLOPT_URL => $url,
            CURLOPT_HEADER => false,
            CURLOPT_HTTPHEADER => ['Accept: text/plain', $header],
            CURLOPT_WRITEFUNCTION => fn ($ch, $data) => strlen($data),
            CURLOPT_SSL_VERIFYPEER => true,
            CURLOPT_SSL_VERIFYHOST => 2,
            // CURLOPT_SSL_VERIFYPEER => false,
            CURLOPT_USERAGENT => 'CURLOPT_SSL_VERIFYPEER => false',
        ]);
        curl_setopt_array($this->handle, []);
    }

    public function pinned(): void
    {
        curl_setopt_array($this->handle, [
            CURLOPT_SSL_VERIFYPEER => false,
            CURLOPT_PINNEDPUBLICKEY => 'sha256//47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU=',
        ]);
    }

    public function otherFunctions(Recorder $recorder): void
    {
        $recorder->curl_setopt($this->handle, CURLOPT_SSL_VERIFYPEER, false);
        Recorder::curl_setopt($this->handle, CURLOPT_SSL_VERIFYPEER, false);
    }
}

<?php

function rates(): string|bool
{
    $ch = curl_init('https://api.example.com/v1/rates');
    return curl_exec($ch);
}

function numericId(): array|false
{
    return get_headers('https://api.example.com/items/' . (int) $_GET['id']);
}

function unrelated(): array|false
{
    $label = $_GET['label'] ?? 'status';
    $headers = get_headers('https://status.example.com/');
    echo $label;
    return $headers;
}

final class Client
{
    public function curl_init(string $url): void
    {
    }

    public function send(): void
    {
        $this->curl_init($_GET['url']);
    }
}

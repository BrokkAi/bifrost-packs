<?php

final class Mailer
{
    public string $host = '';

    public function save(): void
    {
        $this->host = $_POST['host'];
    }

    public function connect(): mixed
    {
        return fsockopen($this->host, 25);
    }
}

function configured(array $config): mixed
{
    return fsockopen($config['host'], 25);
}

function fromEnvironment(): mixed
{
    return fsockopen(getenv('SMTP_HOST'), 25);
}

function resolved(): mixed
{
    return fsockopen(gethostbyname('status.example'), 80);
}

function resolvedRequest(): mixed
{
    return fsockopen(gethostbyname($_GET['host']), 80);
}

function fromMap(): mixed
{
    $hosts = ['live' => 'status.example', 'test' => 'test.status.example'];
    return fsockopen($hosts[$_GET['env']], 80);
}

function castPort(): mixed
{
    return stream_socket_client('tcp://status.example:' . (int) $_GET['port']);
}

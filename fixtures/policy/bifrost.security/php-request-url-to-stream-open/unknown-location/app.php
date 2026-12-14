<?php

final class Settings
{
    public string $feed = '';

    public function save(): void
    {
        $this->feed = $_POST['feed'];
    }

    public function load(): string|false
    {
        return file_get_contents($this->feed);
    }
}

function rewritten(): string|false
{
    $url = filter_var($_GET['url'], FILTER_VALIDATE_URL);
    return file_get_contents(rewrite_url($url));
}

function fromMap(): string|false
{
    $feeds = ['news' => 'https://feeds.example/news.xml', 'jobs' => 'https://feeds.example/jobs.xml'];
    return file_get_contents($feeds[$_GET['feed']]);
}

function configured(array $config): mixed
{
    return fopen($config['feed'], 'rb');
}

function fromEnvironment(): string|false
{
    return file_get_contents(getenv('FEED_URL'));
}

function castInCall(): string|false
{
    return file_get_contents('/srv/reports/' . (int) $_GET['id'] . '.json');
}

function castBefore(): string|false
{
    $id = (int) $_GET['id'];
    return file_get_contents('/srv/reports/' . $id . '.json');
}

function filteredNumber(): string|false
{
    $id = filter_var($_GET['id'], FILTER_VALIDATE_INT);
    return file_get_contents('/srv/reports/' . $id . '.json');
}

<?php

namespace App\Import;

final class DraftRepository
{
    public function load(string $id): string
    {
        return $id;
    }

    public static function open(string $id): string
    {
        return $id;
    }
}

final class FeedController
{
    public function shippedPath(): \SimpleXMLElement|false
    {
        $page = $_GET['page'];
        return \simplexml_load_file('/srv/app/feeds/default.xml');
    }

    public function shippedRelativePath(): \SimpleXMLElement|false
    {
        return \simplexml_load_file(__DIR__ . '/default.xml');
    }

    public function fixedList(): \SimpleXMLElement|false
    {
        $feed = $_GET['feed'] === 'news' ? '/srv/app/feeds/news.xml' : '/srv/app/feeds/default.xml';
        return \simplexml_load_file($feed);
    }

    public function lookalikeMethod(DraftRepository $drafts): string
    {
        return $drafts->load($_GET['id']);
    }

    public function lookalikeStaticMethod(): string
    {
        return DraftRepository::open($_GET['id']);
    }

    public function lookalikeFunction(): string
    {
        return simplexml_load_file($_GET['name']);
    }
}

function simplexml_load_file(string $name): string
{
    return $name;
}

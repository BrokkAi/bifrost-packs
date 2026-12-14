<?php

use function simplexml_load_file as load_feed;

const DEFAULT_FEED = '/srv/app/feeds/default.xml';
const LIBXML_FEED_URL = 'https://feeds.example.com/default.xml';

final class FeedImporter
{
    private string $feedUrl = '';

    public function __construct(private array $config)
    {
    }

    public function configuredArray(): SimpleXMLElement|false
    {
        return simplexml_load_file($this->config['feed_url']);
    }

    // A request value stored by one request and loaded by a later one.
    public function saveFeed(): void
    {
        $this->feedUrl = $_POST['feed_url'];
    }

    public function savedFeed(): SimpleXMLElement|false
    {
        return simplexml_load_file($this->feedUrl);
    }

    public function savedFeedInLocal(): SimpleXMLElement|false
    {
        $url = $this->feedUrl;
        return simplexml_load_file($url);
    }

    // A variable named like an exempt function is still a variable.
    public function savedFeedInLocalNamedTrim(): SimpleXMLElement|false
    {
        $trim = $this->feedUrl;
        return simplexml_load_file($trim);
    }

    public function savedFeedThroughAlias(): SimpleXMLElement|false
    {
        return load_feed($this->feedUrl);
    }

    public function configuredFolder(): SimpleXMLElement|false
    {
        return simplexml_load_file($this->config['folder'] . '/feed.xml');
    }

    public function parameter(string $path): SimpleXMLElement|false
    {
        return simplexml_load_file($path);
    }

    public function constant(): SimpleXMLElement|false
    {
        return simplexml_load_file(DEFAULT_FEED);
    }

    public function constantNamedLikeLibxml(): SimpleXMLElement|false
    {
        return simplexml_load_file(LIBXML_FEED_URL);
    }

    // The request value picks the entry; the entry itself is stored.
    public function configuredByRequestKey(): SimpleXMLElement|false
    {
        return simplexml_load_file($this->config[$_GET['feed']]);
    }

    public function lookedUpByRequestKey(): SimpleXMLElement|false
    {
        return simplexml_load_file($this->find($_GET['feed']));
    }

    private function find(string $key): string
    {
        return $this->config[$key];
    }

    public function environment(): SimpleXMLElement|false
    {
        return simplexml_load_file(filename: getenv('FEED_URL'));
    }

    public function configuredReader(): XMLReader|bool
    {
        return XMLReader::open($this->config['sitemap_url']);
    }

    public function configuredDocument(): void
    {
        $dom = new DOMDocument();
        $dom->load($this->config['document_url']);
    }
}

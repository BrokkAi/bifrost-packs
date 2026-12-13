<?php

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

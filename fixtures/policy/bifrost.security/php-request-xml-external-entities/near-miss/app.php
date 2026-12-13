<?php

namespace App\Import;

final class TemplateStore
{
    public function loadXML(string $name, int $options): string
    {
        return $name;
    }
}

final class ImportController
{
    public function defaultOptions(): \SimpleXMLElement|false
    {
        return \simplexml_load_string($_POST['xml']);
    }

    public function harmlessOptions(): \SimpleXMLElement|false
    {
        return \simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_NONET | LIBXML_NOCDATA);
    }

    public function zeroOptions(): \SimpleXMLElement|false
    {
        return \simplexml_load_string($_POST['xml'], 'SimpleXMLElement', 0);
    }

    public function externalEntitiesBlocked(): \SimpleXMLElement|false
    {
        return \simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_NOENT | LIBXML_NO_XXE);
    }

    public function externalEntitiesBlockedByInteger(): \SimpleXMLElement|false
    {
        return \simplexml_load_string($_POST['xml'], 'SimpleXMLElement', 8388610);
    }

    public function externalEntitiesBlockedByIntegerInUnion(): \SimpleXMLElement|false
    {
        return \simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_NOENT | 8388608);
    }

    public function shippedDocument(): \SimpleXMLElement|false
    {
        $locale = $_GET['locale'];
        return \simplexml_load_string('<defaults><locale>en</locale></defaults>', 'SimpleXMLElement', LIBXML_NOENT);
    }

    public function lookalikeMethod(): string
    {
        $store = new TemplateStore();
        return $store->loadXML($_GET['name'], LIBXML_NOENT);
    }

    public function lookalikeFunction(): string
    {
        return simplexml_load_string($_GET['name'], 'layout', LIBXML_NOENT);
    }

    public function documentDefaultOptions(): string
    {
        $dom = new \DOMDocument();
        $dom->loadXML($_POST['xml'], LIBXML_NONET);
        return 'ok';
    }

    public function readerDefaultFlags(): \XMLReader|bool
    {
        return \XMLReader::XML($_POST['xml'], null, LIBXML_NONET);
    }
}

function simplexml_load_string(string $name, string $kind, int $options): string
{
    return $kind . '/' . $name;
}

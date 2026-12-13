<?php

final class SoapController
{
    public function handle(): string
    {
        $dom = new DOMDocument();
        $dom->loadXML(file_get_contents('php://input'), LIBXML_NOENT);
        return $dom->textContent;
    }

    public function entityLoadedDtd(): void
    {
        $dom = new \DOMDocument('1.0', 'UTF-8');
        $dom->loadXML($_POST['xml'], LIBXML_DTDLOAD | LIBXML_DTDATTR);
    }

    public function element(): SimpleXMLElement
    {
        return new SimpleXMLElement($_POST['xml'], LIBXML_NOENT);
    }
}

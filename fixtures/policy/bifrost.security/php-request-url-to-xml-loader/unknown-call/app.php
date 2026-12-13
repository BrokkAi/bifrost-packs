<?php

function unmodeled_helper(): SimpleXMLElement|false
{
    return simplexml_load_file('/srv/app/feeds/' . basename($_GET['name']));
}

function unknown_receiver($document): void
{
    $document->load($_GET['url']);
}

// PHP method and function names are case-insensitive.
function mixed_case_method(): void
{
    $dom = new DOMDocument();
    $dom->Load($_GET['url']);
}

function named_argument_on_method(): XMLReader|bool
{
    return XMLReader::open(uri: $_GET['url']);
}

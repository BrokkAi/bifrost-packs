<?php

function import_document(): DOMDocument
{
    $dom = new DOMDocument();
    $dom->load($_GET['document']);
    return $dom;
}

function import_quiet(): DOMDocument
{
    $url = trim($_POST['document']);
    $dom = new \DOMDocument('1.0', 'UTF-8');
    $dom->load($url, LIBXML_NOERROR);
    return $dom;
}

// Not a finding: the application ships this document.
function shipped_document(): DOMDocument
{
    $dom = new DOMDocument();
    $dom->load(__DIR__ . '/template.xml');
    return $dom;
}

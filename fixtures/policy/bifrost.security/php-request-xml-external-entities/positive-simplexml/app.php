<?php

function import_order(): SimpleXMLElement|false
{
    return simplexml_load_string(file_get_contents('php://input'), 'SimpleXMLElement', LIBXML_NOENT);
}

function import_invoice(): SimpleXMLElement|false
{
    $body = trim($_POST['invoice']);
    return \simplexml_load_string($body, null, \LIBXML_DTDLOAD);
}

function named_options(): SimpleXMLElement|false
{
    return simplexml_load_string($_REQUEST['xml'], options: LIBXML_DTDVALID);
}

function integer_options(): SimpleXMLElement|false
{
    return simplexml_load_string($_COOKIE['profile'], 'SimpleXMLElement', 2);
}

function named_body_source(): SimpleXMLElement|false
{
    return simplexml_load_string(file_get_contents(filename: 'php://input'), 'SimpleXMLElement', 0x2);
}

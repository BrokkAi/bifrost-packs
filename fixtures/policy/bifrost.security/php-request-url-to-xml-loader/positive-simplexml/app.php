<?php

function import_feed(): SimpleXMLElement|false
{
    return simplexml_load_file($_GET['feed']);
}

function preview_feed(): SimpleXMLElement|false
{
    $url = trim($_POST['url']);
    return \simplexml_load_file($url, null, LIBXML_NOCDATA);
}

function named_filename(): SimpleXMLElement|false
{
    return simplexml_load_file(filename: $_REQUEST['url']);
}

function shipped_folder(): SimpleXMLElement|false
{
    return simplexml_load_file('/srv/app/feeds/' . $_COOKIE['theme'] . '.xml');
}

function fixed_host(): SimpleXMLElement|false
{
    return simplexml_load_file("https://api.example.com/feeds/{$_GET['id']}.xml");
}

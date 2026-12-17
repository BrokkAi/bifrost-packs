<?php

function preview_feed(): SimpleXMLElement|false
{
    $url = trim($_POST['url']);
    return simplexml_load_file($url);
}

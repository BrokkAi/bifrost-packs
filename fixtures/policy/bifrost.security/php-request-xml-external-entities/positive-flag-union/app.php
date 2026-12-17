<?php

function constant_union(): SimpleXMLElement|false
{
    return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_NONET | LIBXML_NOENT | LIBXML_NOCDATA);
}

function variable_union(int $extra): SimpleXMLElement|false
{
    return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', $extra | LIBXML_NOENT);
}

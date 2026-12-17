<?php

function static_reader(): XMLReader|bool
{
    return XMLReader::XML($_POST['xml'], null, LIBXML_NOENT);
}

function static_reader_body(): XMLReader|bool
{
    $body = file_get_contents('php://input');
    return XMLReader::XML($body, 'UTF-8', LIBXML_DTDLOAD);
}

function instance_reader(): void
{
    $reader = new XMLReader();
    $reader->XML($_GET['xml'], null, LIBXML_NOENT);
    while ($reader->read()) {
        echo $reader->value;
    }
}

<?php

// PHP method and function names are case-insensitive. These calls do parse
// request XML with entity substitution, but the engine does not bind them yet.
function lower_case_method(): void
{
    $dom = new DOMDocument();
    $dom->loadXml($_POST['xml'], LIBXML_NOENT);
}

function mixed_case_function(): SimpleXMLElement|false
{
    return SimpleXML_Load_String($_POST['xml'], 'SimpleXMLElement', LIBXML_NOENT);
}

function skipped_optional_argument(): XMLReader|bool
{
    return XMLReader::XML($_GET['xml'], flags: LIBXML_NOENT);
}

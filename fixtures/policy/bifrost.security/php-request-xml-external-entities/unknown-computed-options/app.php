<?php

const APP_XML_FLAGS = LIBXML_NOENT;
const LIBXML_PARSE_OPTIONS = LIBXML_NOENT;

final class XmlImporter
{
    private int $flags = 0;

    public function parameter(int $flags): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', $flags);
    }

    public function local(): SimpleXMLElement|false
    {
        $flags = LIBXML_NONET;
        $flags |= LIBXML_NOENT;
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', $flags);
    }

    public function property(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], options: $this->flags | LIBXML_NONET);
    }

    public function projectConstant(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', APP_XML_FLAGS);
    }

    public function configured(): XMLReader|bool
    {
        return XMLReader::XML($_POST['xml'], null, (int) getenv('XML_FLAGS'));
    }

    public function conditional(bool $expand): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', $expand ? LIBXML_NOENT : 0);
    }

    public function masked(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_NOENT & ~LIBXML_NOENT);
    }

    public function projectConstantNamedLikeLibxml(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_PARSE_OPTIONS);
    }

    public function projectConstantInUnion(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_PARSE_OPTIONS | LIBXML_NONET);
    }

    public function saveOption(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_NOXMLDECL);
    }

    // LIBXML_NO_XXE as an integer blocks external entities only from libxml 2.13.
    public function integerNoXxe(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', 8388610);
    }

    public function integerNoXxeInUnion(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_NOENT | 8388608);
    }

    // Without strict_types PHP converts '2' and 2.0 to the integer 2.
    public function stringOption(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', '2');
    }

    public function stringInUnion(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_NONET | '2');
    }

    public function arrayIndexInUnion(array $flags): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', LIBXML_NONET | $flags[2]);
    }

    public function floatOption(): SimpleXMLElement|false
    {
        return simplexml_load_string($_POST['xml'], 'SimpleXMLElement', 2.0);
    }
}

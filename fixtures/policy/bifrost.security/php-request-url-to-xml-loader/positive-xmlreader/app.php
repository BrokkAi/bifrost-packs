<?php

function static_reader(): XMLReader|bool
{
    return XMLReader::open($_GET['sitemap']);
}

function instance_reader(): void
{
    $reader = new XMLReader();
    $reader->open($_POST['sitemap'], 'UTF-8');
}

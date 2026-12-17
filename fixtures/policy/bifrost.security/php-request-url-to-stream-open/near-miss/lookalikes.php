<?php

namespace Feeds;

final class Archive
{
    public function file_get_contents(string $name): string
    {
        return 'archive entry ' . $name;
    }
}

function fopen(string $name, string $mode): string
{
    return $mode . $name;
}

function archived(Archive $archive): string
{
    return $archive->file_get_contents($_GET['name']);
}

function ownFopen(): string
{
    return fopen($_GET['name'], 'r');
}

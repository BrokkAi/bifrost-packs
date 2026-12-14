<?php

namespace App\Storage;

final class Files
{
    private string $root = '/srv/files/';

    public function read(string $name): string|false
    {
        $name = str_replace('../', '', $name);
        return file_get_contents($this->root . $name);
    }

    public function windows(string $name): string
    {
        $name = \str_replace("..\\", "", $name);
        return $this->root . str_ireplace('/../', '', $name);
    }

    public function arrays(string $name): string
    {
        $name = str_replace(['../', '..\\'], '', $name);
        return str_replace(array('../', './'), array('', ''), $name);
    }

    public function separator(string $name): string
    {
        return str_replace('..' . DIRECTORY_SEPARATOR, '', $name);
    }

    public function named(string $name): string
    {
        return str_replace(search: '../', replace: '', subject: $name);
    }

    public function emptyReplacements(string $name): string
    {
        return str_replace(['../', '..\\'], [], $name);
    }

    public function patterns(string $name): string
    {
        $name = preg_replace('/\.\.\//', '', $name);
        $name = preg_replace('#(\.\./)+#', '', $name);
        $name = preg_replace('~\.\.[/\\\\]~i', '', $name);
        return preg_replace('#\.\./|\.\.\\\\#', '', $name);
    }

    public function eachName(array $names): array
    {
        foreach ($names as $key => $name) {
            $names[$key] = str_replace('../', '', $name);
        }
        return array_map(fn (string $name) => $this->root . str_replace('../', '', $name), $names);
    }

    public function rows(\PDOStatement $rows): iterable
    {
        while ($row = $rows->fetch()) {
            yield str_replace('../', '', $row['file']);
        }
    }

    public function partlyNamed(string $name): string
    {
        $name = str_replace('../', replace: '', subject: $name);
        return str_replace('..\\', '', subject: $name);
    }

    public function partlyBase(string $folder, string $name): string
    {
        return str_replace('../', '', basename($folder) . '/' . $name);
    }
}

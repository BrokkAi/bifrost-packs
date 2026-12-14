<?php

namespace App\Storage;

final class Files
{
    public function untilStable(string $name): string
    {
        do {
            $before = $name;
            $name = str_replace('../', '', $name);
        } while ($name !== $before);
        return $name;
    }

    public function untilSameLength(string $name): string
    {
        do {
            $length = strlen($name);
            $name = str_replace('../', '', $name);
        } while (strlen($name) !== $length);
        return $name;
    }

    public function dots(string $name): string
    {
        $name = str_replace('..', '', $name);
        $name = str_replace(['../', '..\\', '..'], '', $name);
        return str_replace(['..', './'], '', $name);
    }

    public function slashes(string $name): string
    {
        return str_replace(['../', '/', '\\'], '', $name);
    }

    public function patterns(string $name): string
    {
        $name = preg_replace('/\.{2,}\//', '', $name);
        $name = preg_replace('/\.\.\/?/', '', $name);
        return preg_replace('/\.\.+/', '', $name);
    }

    public function check(string $name): void
    {
        if (str_replace('../', '', $name) !== $name) {
            throw new \InvalidArgumentException('bad name');
        }
    }

    public function lastPart(string $name): string
    {
        return basename(str_replace('../', '', $name));
    }

    public function lastPartFirst(string $name): string
    {
        return str_replace('../', '', basename($name));
    }

    public function otherText(string $css, string $prefix, string $class): array
    {
        return [
            str_replace('../images/', '', $css),
            str_replace('...', '', $css),
            str_replace($prefix, '', $class),
            str_replace('../', '/assets/', $css),
        ];
    }

    public function relative(string $root, string $path): string
    {
        $path = str_replace($root, '', $path);
        return preg_replace('#^' . preg_quote(PUBLIC_DIR, '#') . '#', '', $path);
    }

    public function otherMethod(Text $text, string $name): string
    {
        return $text->str_replace('../', '', $name);
    }
}

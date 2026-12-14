<?php

namespace App\Storage;

final class Files
{
    private const ROOT = '/srv/files/';

    public function confined(string $name): ?string
    {
        $path = realpath(self::ROOT . str_replace('../', '', $name));
        return $path !== false && str_starts_with($path, self::ROOT) ? $path : null;
    }

    public function notConfined(string $name): string
    {
        $path = self::ROOT . str_replace('../', '', $name);
        log_access(realpath(self::ROOT));
        return $path;
    }

    public function lastPart(string $name): string
    {
        $name = str_replace('../', '', $name);
        return self::ROOT . basename($name);
    }

    public function rejected(string $name): string
    {
        $name = str_replace('../', '', $name);
        if (strpos($name, '..') !== false) {
            throw new \InvalidArgumentException('bad name');
        }
        return self::ROOT . $name;
    }

    public function untilNoneReplaced(string $name): string
    {
        do {
            $name = str_replace('../', '', $name, $count);
        } while ($count > 0);
        return $name;
    }

    public function untilBreak(string $name): string
    {
        while (true) {
            $next = str_replace('../', '', $name);
            if ($next === $name) {
                return $name;
            }
            $name = $next;
        }
    }

    public function whileFound(string $name): string
    {
        while (strpos($name, '../') !== false) {
            $name = str_replace('../', '', $name);
        }
        while (preg_match('#\.\./#', $name)) {
            $name = preg_replace('#\.\./#', '', $name);
        }
        return $name;
    }

    public function otherLoop(string $name, int $limit): array
    {
        $found = [];
        $try = 0;
        while ($try !== $limit) {
            $found[] = file_get_contents(self::ROOT . $try . str_replace('../', '', $name));
            $try++;
        }
        return $found;
    }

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

    public function untilStableFor(string $name): string
    {
        for ($before = null; $before !== $name;) {
            $before = $name;
            $name = str_replace('../', '', $name);
        }
        return $name;
    }
}

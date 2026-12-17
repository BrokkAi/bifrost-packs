<?php

namespace App\View;

interface Engine
{
    public function eval(string $template): string;
}

final class Template
{
    public function __construct(private Engine $engine)
    {
    }

    public function render(string $template): string
    {
        return $this->engine->eval($template);
    }

    public static function create_function(string $args, string $code): string
    {
        return $args . $code;
    }

    public static function build(string $code): string
    {
        return self::create_function('', $code);
    }

    public function callbacks(string $code, callable $eval, callable $create_function): array
    {
        return [$eval($code), $create_function('', $code)];
    }

    public function constantCode(): array
    {
        return [
            eval('return 42;'),
            eval("return \"\$5 and $6\";"),
            eval("return '$$ $\\x';"),
            eval('return ' /* joined */ . '42;' . PHP_EOL),
            eval(('return 1;')),
            eval('return ' . 0x1F . ' + ' . 1.5e3 . ';'),
            eval(<<<'PHP'
                $value = 42;
                return $value;
                PHP),
            eval(<<<PHP
                \$value = 42;
                return \$value;
                PHP),
        ];
    }

    public function constantFunction(): callable
    {
        return \create_function('$value', 'return $value * 2;');
    }
}

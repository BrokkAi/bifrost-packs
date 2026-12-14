<?php

namespace App\Rules;

final class Expression
{
    public string $code = '';

    public function variable(string $code): mixed
    {
        return eval($code);
    }

    public function concatenated(string $expression): mixed
    {
        return eval('return ' . $expression . ';');
    }

    public function interpolated(string $expression): mixed
    {
        return eval("return $expression;");
    }

    public function bracedInterpolation(array $row): mixed
    {
        return eval("return {$row['rule']};");
    }

    public function heredoc(string $expression): mixed
    {
        return eval(<<<PHP
            return $expression;
            PHP);
    }

    public function property(): mixed
    {
        return @eval($this->code);
    }

    public function file(string $path): mixed
    {
        return eval('?>' . file_get_contents($path));
    }

    public function variableAfterDollar(string $price): mixed
    {
        return eval("return '$$price';");
    }

    public function conditional(bool $strict): mixed
    {
        return eval($strict ? 'return 1;' : 'return 0;');
    }
}

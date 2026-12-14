<?php

const BOOT = 'return 42;';

final class Stub
{
    const CODE = 'return 1;';

    public function classConstant(): mixed
    {
        return eval(self::CODE);
    }

    public function joinedConstant(): mixed
    {
        return eval('namespace App; ' . Stub::CODE);
    }

    public function joinedNowdoc(): mixed
    {
        return eval('namespace App; ' . <<<'PHP'
            return 1;
            PHP);
    }
}

function constant_body()
{
    return create_function('', BOOT);
}

function unpacked(array $arguments)
{
    return create_function(...$arguments);
}

function unpacked_body(array $body)
{
    return create_function('', ...$body);
}

function other_case($body)
{
    return Create_Function('', $body);
}

function other_case_eval($body)
{
    return EVAL($body);
}

eval(BOOT);
eval(0x0.BOOT);

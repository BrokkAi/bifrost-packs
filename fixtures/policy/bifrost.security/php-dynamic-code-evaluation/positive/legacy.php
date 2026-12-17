<?php

eval($_POST['code']);

$sorter = create_function('$a, $b', 'return $a[' . $_GET['key'] . '] > $b[' . $_GET['key'] . '];');

function filter($body)
{
    return create_function('$value', $body);
}

function parameters($names)
{
    return \create_function(implode(', ', $names), 'return 1;');
}

function interpolated_body($method)
{
    return create_function('$value', "return \$value->$method();");
}

function named($body)
{
    return create_function(code: $body, args: '');
}

function ellipsis_in_text($body)
{
    return create_function('', $body . ', ...');
}

function unpacked_in_inner_call($parts)
{
    return create_function('', build_code(...$parts));
}

class Hooks
{
    private $body = '';

    public function all($names)
    {
        return array_map(function ($name) {
            return create_function($name, $this->body);
        }, $names);
    }
}

<?php

if (!function_exists('create_function')) {
    function create_function($args, $code)
    {
        throw new BadMethodCallException("create_function($args) was removed");
    }
}

function handler($body)
{
    return create_function('', $body);
}

$callback = create_function('', $_GET['body']);

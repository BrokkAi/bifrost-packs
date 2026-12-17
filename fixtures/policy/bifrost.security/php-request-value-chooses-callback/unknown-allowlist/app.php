<?php
function listed(): mixed
{
    $action = $_GET['action'];
    if (!in_array($action, ['index', 'show'], true)) {
        return null;
    }

    return call_user_func($action);
}

function mapped(): mixed
{
    $actions = ['list' => 'listItems'];

    return call_user_func($actions[$_GET['action']] ?? 'index');
}

function prefixed(): mixed
{
    return call_user_func('action_' . $_GET['action']);
}

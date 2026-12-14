<?php
final class Controller
{
    public function dispatch(): mixed
    {
        return call_user_func([$this, $_GET['action']]);
    }

    public function dispatchExisting(): mixed
    {
        $method = $_GET['action'];
        if (!method_exists($this, $method)) {
            return null;
        }

        return call_user_func_array([$this, $method], []);
    }
}

function jsonp(array $data): mixed
{
    return call_user_func($_POST['callback'], $data);
}

function sorted(array $rows): array
{
    usort($rows, $_GET['sort']);

    return $rows;
}

function replace(string $text): ?string
{
    return preg_replace_callback('/x/', $_REQUEST['with'], $text);
}

function numberAsData(): mixed
{
    return call_user_func($_GET['callback'], (int) $_GET['page']);
}

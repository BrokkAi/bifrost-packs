<?php

function page(): void
{
    include __DIR__ . '/pages/' . $_GET['page'] . '.php';
}

function form(): void
{
    include_once 'includes/forms/' . $_POST['type'] . '.inc.php';
}

function view(): void
{
    $view = $_REQUEST['view'];
    require "views/$view.php";
}

function theme(): void
{
    $theme = trim($_COOKIE['theme']);
    require_once 'themes/' . $theme . '/header.php';
}

function whole(): mixed
{
    return include $_GET['file'];
}

final class Loader
{
    public function load(): void
    {
        $name = $_GET['module'];
        include 'modules/' . $name . '.php';
    }
}

function trimmed(): void
{
    include 'pages/' . trim($_GET['page']) . '.php';
}

function sameName(string $name): string
{
    return $name;
}

function throughHelper(): void
{
    include sameName($_GET['page']) . '.php';
}

function coalesced(): void
{
    include $_GET['page'] ?? 'pages/home.php';
}

function fallback(bool $useDefault): void
{
    include ($useDefault ? 'pages/home.php' : $_GET['page']);
}

function remote(): void
{
    include 'http://' . $_GET['host'] . '/view.php?v=1';
}

function storedInList(): void
{
    $pages = [$_GET['page']];
    include $pages[0];
}

function wholeQuery(): void
{
    $query = $_GET;
    include 'pages/' . $query['page'] . '.php';
}

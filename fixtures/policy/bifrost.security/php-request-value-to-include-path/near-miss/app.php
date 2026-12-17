<?php

function baseName(): void
{
    include 'pages/' . basename($_GET['page']) . '.php';
}

function numericId(): void
{
    include 'pages/page' . (int) $_GET['id'] . '.php';
}

function fixed(): void
{
    require_once __DIR__ . '/config.php';
}

function unrelated(): void
{
    $lang = 'en';
    $title = $_GET['title'];
    echo $title;
    include "lang/$lang.php";
}

final class Renderer
{
    private string $layout = 'main';

    public function render(): void
    {
        include 'layouts/' . $this->layout . '.php';
    }
}

function isSet(): void
{
    include isset($_GET['legacy']) ? 'v1.php' : 'v2.php';
}

function compared(): void
{
    include ($_GET['mode'] === 'print' ? 'print.php' : 'screen.php');
}

function pageFile(string $page): string
{
    return $page === 'about' ? 'pages/about.php' : 'pages/home.php';
}

function fixedHelper(): void
{
    include pageFile($_GET['page']);
}

function fixedMap(): void
{
    include ['home' => 'pages/home.php', 'about' => 'pages/about.php'][$_GET['page']];
}

function pageMap(): void
{
    $pages = ['home' => 'pages/home.php', 'about' => 'pages/about.php'];
    $page = $_GET['page'];
    include $pages[$page];
}

function numericTrimmed(): void
{
    include '/pages/' . (int) trim($_GET['id']) . '.php';
}

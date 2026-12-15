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

function themeFlag(): void
{
    include ($_GET['dark'] ? 'themes/dark.php' : 'themes/light.php');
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

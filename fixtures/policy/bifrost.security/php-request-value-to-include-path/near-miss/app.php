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

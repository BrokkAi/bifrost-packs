<?php

function allowList(): void
{
    $page = $_GET['page'];
    if (!in_array($page, ['home', 'about'], true)) {
        $page = 'home';
    }
    include "pages/$page.php";
}

function pattern(): void
{
    $type = $_POST['type'];
    if (!preg_match('/^[a-z0-9-]+$/', $type)) {
        return;
    }
    include_once 'includes/forms/' . $type . '.inc.php';
}

function matched(): void
{
    $file = match ($_GET['page']) {
        'home' => 'pages/home.php',
        default => 'pages/about.php',
    };
    include $file;
}
